import argparse, csv, json, re, unicodedata
from difflib import SequenceMatcher
from pathlib import Path

def normalize(s):
    s = unicodedata.normalize("NFKC", str(s or "")).casefold().replace("чпк", "чпк")
    s = re.sub(r"[^\w\s]", " ", s, flags=re.UNICODE)
    return " ".join(s.split())

def blocking_key(name, entity_type):
    tokens = normalize(name).split()
    return (str(entity_type).casefold(), tokens[0][:3] if tokens else "")

def similarity(a, b):
    na, nb = normalize(a), normalize(b)
    if not na or not nb: return 0.0
    return SequenceMatcher(None, na, nb).ratio()

def score_pair(row):
    # Blocking: entities of different semantic types are never auto-matched.
    if str(row["left_type"]).casefold() != str(row["right_type"]).casefold():
        return 0.0
    # Two independent signals: character/string similarity and token overlap.
    s1 = similarity(row["left_name"], row["right_name"])
    ta, tb = set(normalize(row["left_name"]).split()), set(normalize(row["right_name"]).split())
    s2 = len(ta & tb) / max(1, len(ta | tb))
    return 0.65*s1 + 0.35*s2

def evaluate(rows, threshold):
    tp=fp=fn=tn=0
    for r in rows:
        pred = score_pair(r) >= threshold
        gold = int(r["label"]) == 1
        if pred and gold: tp+=1
        elif pred and not gold: fp+=1
        elif not pred and gold: fn+=1
        else: tn+=1
    precision=tp/(tp+fp) if tp+fp else 0.0
    recall=tp/(tp+fn) if tp+fn else 0.0
    f1=2*precision*recall/(precision+recall) if precision+recall else 0.0
    return {"tp":tp,"fp":fp,"fn":fn,"tn":tn,"precision":precision,"recall":recall,"f1":f1}

def choose_threshold(rows):
    # Threshold is selected on dev only; test remains untouched for final evaluation.
    candidates=[i/100 for i in range(20,96,2)]
    scored=[(evaluate(rows,t)["f1"],t) for t in candidates]
    return max(scored)[1]

def merge_entities(primary, secondary):
    """Return merged record + reversible provenance snapshot."""
    snapshot={"primary_before":dict(primary),"secondary_before":dict(secondary)}
    merged=dict(primary)
    merged["aliases"]=sorted(set(merged.get("aliases",[])+[secondary.get("name","")]))
    merged["provenance"]=sorted(set(merged.get("provenance",[])+[
        primary.get("source","unknown"), secondary.get("source","unknown")]))
    merged["merged_from"]=sorted(set(merged.get("merged_from",[])+[secondary.get("id","")]))
    return merged, snapshot

def unmerge(snapshot):
    return snapshot["primary_before"], snapshot["secondary_before"]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--pairs",default="quality/pairs_gold.csv")
    ap.add_argument("--split",choices=["dev","test","all"],default="test")
    ap.add_argument("--threshold",type=float)
    args=ap.parse_args()
    with open(args.pairs,encoding="utf-8") as f: rows=list(csv.DictReader(f))
    dev=[r for r in rows if r["split"]=="dev"]
    test=[r for r in rows if r["split"]=="test"]
    threshold=args.threshold if args.threshold is not None else choose_threshold(dev)
    selected=dev if args.split=="dev" else test if args.split=="test" else rows
    print(json.dumps({"threshold_from_dev":threshold,"evaluated_split":args.split,
                      **evaluate(selected,threshold)},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
