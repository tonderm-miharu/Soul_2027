"""Field-level comparison of Japan dashboard extraction and static printable guide."""
import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from html import unescape

class Node:
    def __init__(self, tag="", attrs=()):
        self.tag, self.attrs, self.children = tag, dict(attrs), []
    def text(self):
        return "".join(x.text() if isinstance(x, Node) else x for x in self.children)
    def has_class(self, name):
        return name in self.attrs.get("class", "").split()
    def find_all(self, predicate):
        out = []
        if predicate(self): out.append(self)
        for child in self.children:
            if isinstance(child, Node): out.extend(child.find_all(predicate))
        return out
    def first(self, predicate):
        xs = self.find_all(predicate)
        return xs[0] if xs else None

class TreeParser(HTMLParser):
    VOID = {"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root, self.stack = Node("root"), []
    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs)
        (self.stack[-1] if self.stack else self.root).children.append(node)
        if tag not in self.VOID: self.stack.append(node)
    def handle_startendtag(self, tag, attrs):
        (self.stack[-1] if self.stack else self.root).children.append(Node(tag, attrs))
    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break
    def handle_data(self, data):
        if self.stack: self.stack[-1].children.append(data)

def norm(s):
    return re.sub(r"\\s+", " ", unescape(s or "")).strip()

def pick(node, cls):
    x = node.first(lambda n: n.has_class(cls))
    return norm(x.text()) if x else ""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--guide", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    extracted = json.loads(a.data.read_text(encoding="utf-8"))
    data = extracted["data"]
    parser = TreeParser()
    parser.feed(a.guide.read_text(encoding="utf-8"))
    cards = parser.root.find_all(lambda n: n.has_class("day-card"))
    by_day = {}
    for idx, card in enumerate(cards, 1):
        daynum = idx
        date = pick(card, "day-date-main") + " " + pick(card, "day-date-month")
        title_node = card.first(lambda n: n.tag == "h3" and any(p.has_class("day-title-block") for p in []))
        title_block = card.first(lambda n: n.has_class("day-title-block"))
        title_node = title_block.first(lambda n: n.tag == "h3") if title_block else None
        title = norm(title_node.text()) if title_node else ""
        timeline = []
        for item in card.find_all(lambda n: n.has_class("timeline-item")):
            time = pick(item, "time")
            txt = pick(item, "text")
            timeline.append({"time":time,"text":txt})
        notes = []
        for item in card.find_all(lambda n: n.has_class("note-item")):
            notes.append(norm(item.text()))
        by_day[daynum] = {
            "date_display":date, "title":title,
            "subtitle":pick(title_block,"subtitle") if title_block else "",
            "hotel":pick(card,"day-hotel") if False else pick(card,"name"),
            "price":pick(card,"price"), "timeline":timeline, "notes":notes
        }
    diffs = []
    dashboard_days = data.get("DAYS", [])
    for idx, day in enumerate(dashboard_days, 1):
        guide = by_day.get(idx)
        if not guide:
            diffs.append({"day":idx,"field":"guide_card","dashboard":"present","guide":"missing"})
            continue
        def add(field, left, right, severity="review"):
            if left != right:
                diffs.append({"day":idx,"field":field,"dashboard":left,"guide":right,"severity":severity})
        add("title", norm(day.get("title")), guide["title"])
        add("subtitle", norm(day.get("subtitle")), guide["subtitle"])
        add("hotel", norm(day.get("hotel")), guide["hotel"])
        add("timeline_count", len(day.get("timeline",[])), len(guide["timeline"]))
        if len(day.get("timeline",[])) == len(guide["timeline"]):
            for j,(x,y) in enumerate(zip(day.get("timeline",[]),guide["timeline"]),1):
                add(f"timeline[{j}].text",norm(x.get("text")),y["text"])
        expected_notes = data.get("DAY_NOTES",{}).get(str(idx),[])
        if isinstance(expected_notes,str): expected_notes=[expected_notes]
        expected_notes = [norm(x.get("text") if isinstance(x,dict) else x) for x in expected_notes]
        if expected_notes:
            add("notes_count",len(expected_notes),len(guide["notes"]))
    result = {
        "guide_cards":len(cards), "dashboard_days":len(dashboard_days),
        "compared_days":min(len(cards),len(dashboard_days)),
        "differences":len(diffs), "field_differences":diffs,
        "limitations":["Comparison is literal/text-normalized, not semantic.",
                       "Hotel/price and note source representations may differ by design.",
                       "Only guide timeline text is compared; printed time labels are editorial display values."]
    }
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k!="field_differences"} | {"sample_differences":diffs[:20]},ensure_ascii=False,indent=2))

if __name__ == "__main__": main()
