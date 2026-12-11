"""Read-only, date-keyed comparison of Japan dashboard extraction and printable guide."""
import argparse
import difflib
import json
import re
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

class Node:
    def __init__(self, tag="", attrs=()):
        self.tag, self.attrs, self.children = tag, dict(attrs), []
    def text(self):
        return "".join(x.text() if isinstance(x, Node) else x for x in self.children)
    def has_class(self, name):
        return name in self.attrs.get("class", "").split()
    def find_all(self, predicate):
        found = [self] if predicate(self) else []
        for child in self.children:
            if isinstance(child, Node): found.extend(child.find_all(predicate))
        return found
    def first(self, predicate):
        found = self.find_all(predicate)
        return found[0] if found else None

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

def norm(value):
    value = unicodedata.normalize("NFKC", str(value or "")).lower()
    value = value.replace("&rarr;", "→").replace("&mdash;", "—")
    value = re.sub(r"[\\u200b\\ufeff]", "", value)
    value = re.sub(r"[^\\w\\s→—-]", " ", value, flags=re.UNICODE)
    return re.sub(r"\\s+", " ", value).strip()

def get_text(node, cls):
    x = node.first(lambda n: n.has_class(cls))
    return re.sub(r"\\s+", " ", x.text()).strip() if x else ""

def parse_guide(path):
    parser = TreeParser()
    parser.feed(path.read_text(encoding="utf-8"))
    cards = parser.root.find_all(lambda n: n.has_class("day-card"))
    days = {}
    for card in cards:
        date_day = get_text(card, "day-date-main")
        month = get_text(card, "day-date-month")
        date = f"{date_day} {month}".strip()
        title_block = card.first(lambda n: n.has_class("day-title-block"))
        title_node = title_block.first(lambda n: n.tag == "h3") if title_block else None
        hotel = card.first(lambda n: n.has_class("day-hotel"))
        timeline = []
        timeline_box = card.first(lambda n: n.has_class("day-timeline"))
        if timeline_box:
            for item in timeline_box.find_all(lambda n: n.has_class("timeline-item")):
                timeline.append({"time":get_text(item,"time"),"text":get_text(item,"text")})
        notes = []
        notes_box = card.first(lambda n: n.has_class("day-notes"))
        if notes_box:
            notes = [re.sub(r"\\s+"," ",x.text()).strip()
                     for x in notes_box.find_all(lambda n:n.has_class("note-item"))]
        key = f"{date_day} {month[:3].lower()}"
        days[key] = {
            "date_display":date,
            "title":re.sub(r"\\s+"," ",title_node.text()).strip() if title_node else "",
            "subtitle":get_text(title_block,"subtitle") if title_block else "",
            "hotel":get_text(hotel,"name") if hotel else "",
            "price":get_text(hotel,"price") if hotel else "",
            "timeline":timeline,"notes":notes
        }
    return days

def compare_rows(source, target, text_key="text"):
    """Greedy order-preserving similarity alignment; reports candidates, not verdicts."""
    a = [norm(x.get(text_key)) for x in source]
    b = [norm(x.get(text_key)) for x in target]
    matcher = difflib.SequenceMatcher(a=a,b=b,autojunk=False)
    matched, missing, extra, near = [], [], [], []
    for tag,i1,i2,j1,j2 in matcher.get_opcodes():
        if tag == "equal":
            matched.extend([{"source_index":i+1,"guide_index":j+1,"text":a[i]} for i,j in zip(range(i1,i2),range(j1,j2))])
        elif tag == "replace":
            pairs = min(i2-i1,j2-j1)
            for k in range(pairs):
                ratio = difflib.SequenceMatcher(None,a[i1+k],b[j1+k]).ratio()
                near.append({"source_index":i1+k+1,"guide_index":j1+k+1,
                             "source":source[i1+k].get(text_key),"guide":target[j1+k].get(text_key),
                             "similarity":round(ratio,3)})
            missing.extend([{"source_index":i+1,"text":source[i].get(text_key)} for i in range(i1+pairs,i2)])
            extra.extend([{"guide_index":j+1,"text":target[j].get(text_key)} for j in range(j1+pairs,j2)])
        elif tag == "delete":
            missing.extend([{"source_index":i+1,"text":source[i].get(text_key)} for i in range(i1,i2)])
        elif tag == "insert":
            extra.extend([{"guide_index":j+1,"text":target[j].get(text_key)} for j in range(j1,j2)])
    return {"source_count":len(source),"guide_count":len(target),
            "exact_matches":len(matched),"near_or_reworded":near,
            "source_only_candidates":missing,"guide_only_candidates":extra}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--data",type=Path,required=True)
    ap.add_argument("--guide",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    a=ap.parse_args()
    extracted=json.loads(a.data.read_text(encoding="utf-8"))
    data=extracted["data"]
    guide=parse_guide(a.guide)
    by_date={}
    for day in data["DAYS"]:
        match=re.fullmatch(r"(\\d{1,2})\\.(\\d{1,2})\\.(\\d{4})",day["date"])
        if not match: raise ValueError(f"Unrecognized dashboard date: {day['date']}")
        day_num,month,year=map(int,match.groups())
        month_names=["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"]
        by_date[f"{day_num} {month_names[month-1]}"]=day
    report={"dashboard_days":len(data["DAYS"]),"guide_cards":len(guide),
            "days":[],"summary":{}}
    all_source_only=all_guide_only=all_near=0
    for key,day in by_date.items():
        g=guide.get(key)
        if not g:
            report["days"].append({"day":day["day"],"date":day["date"],"status":"guide_card_missing"})
            continue
        timeline=compare_rows(day.get("timeline",[]),g["timeline"])
        source_notes=data.get("DAY_NOTES",{}).get(str(day["day"]),[])
        source_notes=[{"text":x} for x in source_notes]
        guide_notes=[{"text":x} for x in g["notes"]]
        notes=compare_rows(source_notes,guide_notes)
        all_source_only+=len(timeline["source_only_candidates"])+len(notes["source_only_candidates"])
        all_guide_only+=len(timeline["guide_only_candidates"])+len(notes["guide_only_candidates"])
        all_near+=len(timeline["near_or_reworded"])+len(notes["near_or_reworded"])
        report["days"].append({
            "day":day["day"],"date":day["date"],"status":"matched_by_date",
            "header":{"dashboard_title":day.get("title"),"guide_title":g["title"],
                      "title_similarity":round(difflib.SequenceMatcher(None,norm(day.get("title")),norm(g["title"])).ratio(),3),
                      "dashboard_subtitle":day.get("subtitle"),"guide_subtitle":g["subtitle"],
                      "dashboard_hotel":day.get("hotel"),"guide_hotel":g["hotel"],
                      "dashboard_price":day.get("price"),"guide_price":g["price"]},
            "timeline":timeline,"notes":notes
        })
    guide_only=[{"date_key":k,"guide":v} for k,v in guide.items() if k not in by_date]
    report["guide_only_cards"]=guide_only
    report["summary"]={
        "matched_by_date":sum(x["status"]=="matched_by_date" for x in report["days"]),
        "missing_guide_cards":sum(x["status"]=="guide_card_missing" for x in report["days"]),
        "guide_only_cards":len(guide_only),
        "timeline_and_note_source_only_candidates":all_source_only,
        "timeline_and_note_guide_only_candidates":all_guide_only,
        "near_or_reworded_pairs":all_near,
        "interpretation":"Candidate differences only. Similarity alignment is order-preserving and does not prove omissions or factual contradictions."
    }
    report["limitations"]=[
        "Dates are matched by day number and month, then compared to dashboard dates; year is fixed by dashboard data.",
        "Titles, subtitles, hotel names and prices are exposed side-by-side for human review, not treated as errors.",
        "Schedule and note rows use order-preserving textual alignment; reworded items may be paired imperfectly.",
        "The guide is editorially rewritten, so a source-only or guide-only candidate is not automatically a defect.",
        "Hotel metadata and structured booking data are not equivalent; no booking status is inferred from guide text."
    ]
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
    print(json.dumps({"summary":report["summary"],"sample_days":report["days"][:3]},ensure_ascii=False,indent=2))

if __name__=="__main__": main()
