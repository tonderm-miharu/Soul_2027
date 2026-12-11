#!/usr/bin/env python3
"""Read-only extractor for literal Japan 2026 dashboard data.
CI trigger validation: 2026-12-11."""
import argparse, hashlib, json, re
from pathlib import Path

NAMES = ("TASKS", "POI_URLS", "DAYS", "LOCATIONS", "HOTEL_INFO", "DAY_TASKS", "DAY_NOTES", "CONTACTS", "phases", "WEATHER_ICONS", "WEATHER_DEFAULTS")
TOKEN = re.compile(r"""(?P<ws>\s+)|(?P<line>//[^\n]*)|(?P<block>/\*[\s\S]*?\*/)|(?P<string>'(?:\\(?:\r\n|\r|\n|.)|[^'\\])*'|"(?:\\(?:\r\n|\r|\n|.)|[^"\\])*")|(?P<number>-?(?:\d+\.\d+|\d+)(?:[eE][+-]?\d+)?)|(?P<ident>[A-Za-z_$][\w$]*)|(?P<punct>[{}\[\]:,.])""")

class ExtractError(Exception): pass

def js_string(raw):
    """Decode JavaScript string escapes without corrupting literal Unicode."""
    body = raw[1:-1]
    out, i = [], 0
    simple = {"n":"\n", "r":"\r", "t":"\t", "b":"\b", "f":"\f", "v":"\v", "0":"\0"}
    while i < len(body):
        ch = body[i]
        if ch != "\\":
            out.append(ch); i += 1; continue
        i += 1
        if i >= len(body): raise ExtractError("Trailing backslash in string")
        esc = body[i]
        if esc in ("\n", "\r"):
            if esc == "\r" and i+1 < len(body) and body[i+1] == "\n": i += 1
            i += 1
            continue
        if esc in simple:
            if esc == "0" and i+1 < len(body) and body[i+1].isdigit():
                raise ExtractError("Legacy octal escape is unsupported")
            out.append(simple[esc]); i += 1; continue
        if esc in ("'", '"', "\\", "/"):
            out.append(esc); i += 1; continue
        if esc == "x":
            digits = body[i+1:i+3]
            if len(digits) != 2 or not re.fullmatch(r"[0-9a-fA-F]{2}", digits):
                raise ExtractError("Invalid JavaScript hex escape")
            out.append(chr(int(digits,16))); i += 3; continue
        if esc == "u":
            if i+1 < len(body) and body[i+1] == "{":
                close = body.find("}", i+2)
                digits = body[i+2:close] if close >= 0 else ""
                if not digits or not re.fullmatch(r"[0-9a-fA-F]{1,6}", digits):
                    raise ExtractError("Invalid JavaScript code-point escape")
                code = int(digits,16)
                if code > 0x10ffff: raise ExtractError("Unicode code point out of range")
                out.append(chr(code)); i = close+1; continue
            digits = body[i+1:i+5]
            if len(digits) != 4 or not re.fullmatch(r"[0-9a-fA-F]{4}", digits):
                raise ExtractError("Invalid JavaScript Unicode escape")
            out.append(chr(int(digits,16))); i += 5; continue
        if esc.isdigit(): raise ExtractError("Legacy octal escape is unsupported")
        out.append(esc); i += 1
    return "".join(out)

def lex(src):
    pos = 0
    while pos < len(src):
        m = TOKEN.match(src, pos)
        if not m: raise ExtractError("Unsupported syntax at offset %d: %r" % (pos, src[pos:pos+40]))
        pos = m.end()
        if m.lastgroup not in ("ws", "line", "block"): yield m.lastgroup, m.group()

class Parser:
    def __init__(self, src, refs=None): self.t, self.i, self.refs = list(lex(src)), 0, refs or {}
    def peek(self): return self.t[self.i] if self.i < len(self.t) else (None, None)
    def pop(self):
        x = self.peek()
        if x[0] is None: raise ExtractError("Unexpected end")
        self.i += 1
        return x
    def expect(self, value):
        _, raw = self.pop()
        if raw != value: raise ExtractError("Expected %r, got %r" % (value, raw))
    def value(self):
        kind, raw = self.peek()
        if raw == "{":
            self.pop(); out = {}
            while self.peek()[1] != "}":
                kt, key = self.pop()
                if kt == "string": key = js_string(key)
                elif kt == "number": key = str(int(float(key))) if float(key).is_integer() else key
                elif kt != "ident": raise ExtractError("Invalid object key")
                self.expect(":")
                if key in out: raise ExtractError("Duplicate key: " + key)
                out[key] = self.value()
                if self.peek()[1] == ",": self.pop()
                elif self.peek()[1] != "}": raise ExtractError("Expected comma or }")
            self.expect("}"); return out
        if raw == "[":
            self.pop(); out = []
            while self.peek()[1] != "]":
                out.append(self.value())
                if self.peek()[1] == ",": self.pop()
                elif self.peek()[1] != "]": raise ExtractError("Expected comma or ]")
            self.expect("]"); return out
        if kind == "string": self.pop(); return js_string(raw)
        if kind == "number":
            self.pop()
            return float(raw) if any(c in raw for c in ".eE") else int(raw)
        if kind == "ident":
            self.pop()
            if raw == "true": return True
            if raw == "false": return False
            if raw == "null": return None
            if self.peek()[1] == ".":
                self.pop()
                kt, member = self.pop()
                if kt != "ident" or raw not in self.refs or member not in self.refs[raw]:
                    raise ExtractError("Refusing unresolved symbolic reference: " + raw + "." + str(member))
                return self.refs[raw][member]
            raise ExtractError("Refusing non-literal expression: " + raw)
        raise ExtractError("Unexpected token: " + str(raw))

def constant_span(html, name):
    hits = list(re.finditer(r"\bconst\s+" + re.escape(name) + r"\s*=\s*", html))
    if len(hits) != 1:
        raise ExtractError("%s: expected one declaration, found %d" % (name, len(hits)))
    start = hits[0].end()
    i, stack, quote, esc, line_comment, block_comment = start, [], None, False, False, False
    while i < len(html):
        ch = html[i]
        nxt = html[i+1] if i+1 < len(html) else ""
        if line_comment:
            if ch == "\n": line_comment = False
        elif block_comment:
            if ch == "*" and nxt == "/": block_comment = False; i += 1
        elif quote:
            if esc: esc = False
            elif ch == "\\": esc = True
            elif ch == quote: quote = None
        elif ch in ("'", '"'): quote = ch
        elif ch == "/" and nxt == "/": line_comment = True; i += 1
        elif ch == "/" and nxt == "*": block_comment = True; i += 1
        elif ch in "[{": stack.append("]" if ch == "[" else "}")
        elif ch in "]}":
            if not stack or stack.pop() != ch: raise ExtractError(name + ": unbalanced delimiters")
            if not stack: return start, i+1
        i += 1
    raise ExtractError(name + ": unterminated literal")

def extract(html, name, refs=None):
    start, end = constant_span(html, name)
    return Parser(html[start:end], refs).value()

def source_locator(html, name):
    start, end = constant_span(html, name)
    return {
        "constant": name,
        "start_offset": start,
        "end_offset": end,
        "start_line": html.count("\n", 0, start) + 1,
        "end_line": html.count("\n", 0, end) + 1
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source", type=Path)
    ap.add_argument("--out", type=Path, default=Path("migration/japan-2026"))
    ap.add_argument("--expected-sha", default="4dc3211ab2a03691b71fa966e3a019b2fbc55f5a")
    a = ap.parse_args()
    raw = a.source.read_bytes(); html = raw.decode("utf-8"); sha = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    data, errors, source_locators = {}, [], {}
    if a.expected_sha and sha != a.expected_sha:
        errors.append({"severity":"high","code":"SOURCE_SHA_MISMATCH","expected":a.expected_sha,"actual":sha})
    order = ("TASKS", "POI_URLS", "DAYS", "LOCATIONS", "HOTEL_INFO", "DAY_TASKS", "DAY_NOTES", "CONTACTS", "phases", "WEATHER_ICONS", "WEATHER_DEFAULTS")
    for name in order:
        try:
            data[name] = extract(html, name, {"WEATHER_ICONS": data.get("WEATHER_ICONS", {})})
            source_locators[name] = source_locator(html, name)
            if name == "DAYS":
                span_start, span_end = constant_span(html, name)
                day_records = {}
                for match in re.finditer(r"\bday\s*:\s*(\d+)", html[span_start:span_end]):
                    offset = span_start + match.start()
                    day_number = int(match.group(1))
                    day_records[str(day_number)] = {
                        "path": f"DAYS[day={day_number}]",
                        "start_offset": offset,
                        "line": html.count("\n", 0, offset) + 1
                    }
                source_locators[name]["records"] = day_records
        except Exception as e:
            errors.append({"severity":"high","code":"EXTRACTION_FAILED","constant":name,"message":str(e)})
    if "WEATHER_DEFAULTS" in data and "WEATHER_ICONS" in data:
        reverse = {svg: key for key, svg in data["WEATHER_ICONS"].items()}
        for region, months in data["WEATHER_DEFAULTS"].items():
            for month, record in months.items():
                icon = record.get("icon")
                if icon not in reverse:
                    errors.append({"severity":"high","code":"UNKNOWN_WEATHER_ICON","region":region,"month":month})
                else:
                    record["icon"] = reverse[icon]
    if "DAYS" in data:
        ds = data["DAYS"]; nums = [x.get("day") for x in ds]; dates = [x.get("date") for x in ds]
        checks = [("count_53",len(ds)==53,len(ds)),("unique_day_numbers",len(nums)==len(set(nums)),nums),
                  ("day_numbers_1_to_53",sorted(nums)==list(range(1,54)),sorted(nums)),
                  ("first_date",dates[:1]==["18.9.2026"],dates[:1]),("last_date",dates[-1:]==["9.11.2026"],dates[-1:])]
        for label, ok, actual in checks:
            if not ok: errors.append({"severity":"high","code":"VALIDATION_FAILED","check":label,"actual":actual})
    for name, expected in (("TASKS",26),("CONTACTS",8)):
        if name in data and len(data[name]) != expected:
            errors.append({"severity":"medium","code":"COUNT_MISMATCH","constant":name,"expected":expected,"actual":len(data[name])})
    if "phases" in data and "DAYS" in data:
        phase_days = [d for p in data["phases"] for d in p.get("days", [])]
        if sorted(phase_days) != list(range(1,54)):
            errors.append({"severity":"high","code":"PHASE_DAY_COVERAGE","actual":phase_days})
        phase_ids = [p.get("id") for p in data["phases"]]
        if len(phase_ids) != len(set(phase_ids)):
            errors.append({"severity":"medium","code":"DUPLICATE_PHASE_IDS","ids":phase_ids})
    if "DAYS" in data:
        valid = {x.get("day") for x in data["DAYS"]}
        for key in ("DAY_TASKS","HOTEL_INFO","LOCATIONS","DAY_NOTES"):
            if key in data:
                orphan = sorted(int(k) for k in data[key] if str(k).isdigit() and int(k) not in valid)
                if orphan: errors.append({"severity":"high","code":"ORPHAN_KEYS","constant":key,"keys":orphan})
    relationship_audit = {}
    if "DAYS" in data:
        poi_rows = [(day.get("day"), poi.get("name")) for day in data["DAYS"] for poi in day.get("pois", [])]
        poi_names = {name for _, name in poi_rows}
        map_names = set(data.get("POI_URLS", {}))
        relationship_audit["pois"] = {
            "rows": len(poi_rows), "unique_names": len(poi_names),
            "unique_names_without_map_url": sorted(poi_names - map_names),
            "map_url_keys_not_used_by_day_pois": sorted(map_names - poi_names)
        }
        relationship_audit["day_keyed_metadata"] = {
            key: {"present_days": len(data.get(key, {})),
                  "days_without_entry": sorted(valid - {int(k) for k in data.get(key, {}) if str(k).isdigit()})}
            for key in ("DAY_TASKS", "HOTEL_INFO", "LOCATIONS", "DAY_NOTES")
        }
    if "phases" in data:
        phase_days = [d for phase in data["phases"] for d in phase.get("days", [])]
        relationship_audit["phases"] = {
            "count": len(data["phases"]),
            "day_assignments": len(phase_days),
            "covered_days": sorted(set(phase_days)),
            "duplicate_phase_ids": sorted({p.get("id") for p in data["phases"] if sum(1 for q in data["phases"] if q.get("id") == p.get("id")) > 1})
        }
    report = {"source":{"filename":a.source.name,"sha1":sha,"expected_sha1":a.expected_sha},
              "source_locators":source_locators,
              "counts":{k:len(v) for k,v in data.items()},"relationship_audit":relationship_audit,
              "data":data,"exceptions":errors}
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out/"japan-2026-extracted.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (a.out/"japan-2026-exceptions.json").write_text(json.dumps(errors,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"sha1":sha,"counts":report["counts"],"exceptions":errors},ensure_ascii=False,indent=2))
    if any(x["severity"]=="high" for x in errors): raise SystemExit(2)

if __name__ == "__main__": main()
