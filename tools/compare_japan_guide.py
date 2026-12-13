"""Read-only, date-keyed comparison of Japan dashboard extraction and printable guide."""
import argparse, difflib, json, re, unicodedata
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
    value = re.sub(r"[\u200b\ufeff]", "", value)
    value = re.sub(r"[^\w\s→—-]", " ", value, flags=re.UNICODE)
    return re.sub(r"\s+", " ", value).strip()

def get_text(node, cls):
    x = node.first(lambda n: n.has_class(cls))
    return re.sub(r"\s+", " ", x.text()).strip() if x else ""

def parse_guide(path):
    parser = TreeParser()
    parser.feed(path.read_text(encoding="utf-8"))
    cards = parser.root.find_all(lambda n: n.has_class("day-card"))
    days = {}
    for card in cards:
        day_number = get_text(card, "day-date-main")
        month = get_text(card, "day-date-month")
        key = f"{int(day_number)} {month[:3].lower()}"
        title_block = card.first(lambda n: n.has_class("day-title-block"))
        title_node = title_block.first(lambda n: n.tag == "h3") if title_block else None
        hotel = card.first(lambda n: n.has_class("day-hotel"))
        timeline_box = card.first(lambda n: n.has_class("day-timeline"))
        timeline = []
        if timeline_box:
            for item in timeline_box.find_all(lambda n: n.has_class("timeline-item")):
                timeline.append({"time":get_text(item,"time"),"text":get_text(item,"text")})
        notes_box = card.first(lambda n: n.has_class("day-notes"))
        notes = [re.sub(r"\s+"," ",x.text()).strip() for x in notes_box.find_all(lambda n:n.has_class("note-item"))] if notes_box else []
        if key in days: raise ValueError(f"Duplicate guide day key: {key}")
        days[key] = {
            "date_display":f"{day_number} {month}",
            "title":re.sub(r"\s+"," ",title_node.text()).strip() if title_node else "",
            "subtitle":get_text(title_block,"subtitle") if title_block else "",
            "hotel":get_text(hotel,"name") if hotel else "",
            "price":get_text(hotel,"price") if hotel else "",
            "timeline":timeline,"notes":notes
        }
    return days

def align_rows(source, target):
    a=[norm(x.get("text")) for x in source]
    b=[norm(x.get("text")) for x in target]
    matcher=difflib.SequenceMatcher(a=a,b=b,autojunk=False)
    near=[]; source_only=[]; guide_only=[]; exact=0
    for tag,i1,i2,j1,j2 in matcher.get_opcodes():
        if tag=="equal":
            exact += i2-i1
        elif tag=="replace":
            pairs=min(i2-i1,j2-j1)
            for k in range(pairs):
                ratio=difflib.SequenceMatcher(None,a[i1+k],b[j1+k]).ratio()
                near.append({"source_index":i1+k+1,"guide_index":j1+k+1,
                    "source":source[i1+k].get("text"),"guide":target[j1+k].get("text"),
                    "similarity":round(ratio,3)})
            source_only.extend([{"index":i+1,"text":source[i].get("text")} for i in range(i1+pairs,i2)])
            guide_only.extend([{"index":j+1,"text":target[j].get("text")} for j in range(j1+pairs,j2)])
        elif tag=="delete":
            source_only.extend([{"index":i+1,"text":source[i].get("text")} for i in range(i1,i2)])
        elif tag=="insert":
            guide_only.extend([{"index":j+1,"text":target[j].get("text")} for j in range(j1,j2)])
    return {"source_count":len(source),"guide_count":len(target),"exact_matches":exact,
            "near_or_reworded":near,"source_only_candidates":source_only,"guide_only_candidates":guide_only}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--data",type=Path,required=True)
    ap.add_argument("--guide",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    data=json.loads(args.data.read_text(encoding="utf-8"))["data"]
    guide=parse_guide(args.guide)
    months=["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"]
    dashboard={}
    for day in data["DAYS"]:
        m=re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{4})",day["date"])
        if not m: raise ValueError(f"Unrecognized dashboard date: {day['date']}")
        d,mo,year=map(int,m.groups())
        key=f"{d} {months[mo-1]}"
        if key in dashboard: raise ValueError(f"Duplicate dashboard day key: {key}")
        dashboard[key]=day
    result={"dashboard_days":len(dashboard),"guide_cards":len(guide),"days":[],"guide_only_cards":[]}
    totals={"matched_by_date":0,"missing_guide_cards":0,"timeline_source_only":0,
            "timeline_guide_only":0,"notes_source_only":0,"notes_guide_only":0,
            "timeline_near_or_reworded":0,"notes_near_or_reworded":0}
    for key,day in dashboard.items():
        g=guide.get(key)
        if not g:
            totals["missing_guide_cards"]+=1
            result["days"].append({"day":day["day"],"date":day["date"],"status":"guide_card_missing"})
            continue
        totals["matched_by_date"]+=1
        timeline=align_rows(day.get("timeline",[]),g["timeline"])
        source_notes=data.get("DAY_NOTES",{}).get(str(day["day"]),[])
        notes=align_rows([{"text":x} for x in source_notes],[{"text":x} for x in g["notes"]])
        totals["timeline_source_only"]+=len(timeline["source_only_candidates"])
        totals["timeline_guide_only"]+=len(timeline["guide_only_candidates"])
        totals["notes_source_only"]+=len(notes["source_only_candidates"])
        totals["notes_guide_only"]+=len(notes["guide_only_candidates"])
        totals["timeline_near_or_reworded"]+=len(timeline["near_or_reworded"])
        totals["notes_near_or_reworded"]+=len(notes["near_or_reworded"])
        result["days"].append({"day":day["day"],"date":day["date"],"status":"matched_by_date",
            "header":{"dashboard_title":day.get("title"),"guide_title":g["title"],
                "title_similarity":round(difflib.SequenceMatcher(None,norm(day.get("title")),norm(g["title"])).ratio(),3),
                "dashboard_subtitle":day.get("subtitle"),"guide_subtitle":g["subtitle"],
                "dashboard_hotel":day.get("hotel"),"guide_hotel":g["hotel"],
                "dashboard_price":day.get("price"),"guide_price":g["price"]},
            "timeline":timeline,"notes":notes})
    result["guide_only_cards"]=[{"date_key":k,"guide":v} for k,v in guide.items() if k not in dashboard]
    totals["guide_only_cards"]=len(result["guide_only_cards"])
    result["summary"]=totals
    result["interpretation"]="Candidate differences only. Order-preserving text alignment does not prove omissions or factual contradictions."
    result["limitations"]=[
        "Day cards are matched by numeric day-of-month and month; the dashboard supplies the year.",
        "Header fields are displayed side-by-side for human review, not automatically treated as errors.",
        "Schedule and note rows use order-preserving text alignment; reworded items may be paired imperfectly.",
        "A source-only or guide-only row is a review candidate, not automatically a defect.",
        "Booking metadata is not inferred from editorial guide labels or prices."
    ]
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"summary":totals,"sample_days":result["days"][:3]},ensure_ascii=False,indent=2))

if __name__=="__main__": main()
