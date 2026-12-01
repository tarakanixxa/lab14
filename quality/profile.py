import argparse, json
from pathlib import Path

def profile(records):
    n=len(records)
    required=("id","name","type","source","updated_at")
    complete=sum(all(str(r.get(k,"")).strip() for k in required) for r in records)
    ids=[r.get("id") for r in records]
    names=[(str(r.get("type","")).casefold(),str(r.get("name","")).casefold().strip()) for r in records]
    with_source=sum(bool(r.get("source")) for r in records)
    with_date=sum(bool(r.get("updated_at")) for r in records)
    valid=sum(bool(r.get("id") and r.get("name") and r.get("type")) for r in records)
    return {
      "record_count":n,
      "completeness":complete/n if n else 0,
      "consistency_duplicate_ids":len(ids)-len(set(ids)),
      "uniqueness_duplicate_name_type":len(names)-len(set(names)),
      "provenance_coverage":with_source/n if n else 0,
      "freshness_date_coverage":with_date/n if n else 0,
      "validity_required_fields":valid/n if n else 0,
      "accessibility_local_read_success":True,
      "accuracy_expert_sample":None,
      "note":"accuracy requires >=30 manually verified records; local read is not proof of Neo4j availability"
    }
def main():
    p=argparse.ArgumentParser(); p.add_argument("--input",default="quality/data/entities.json"); p.add_argument("--out",default="quality/metrics.json")
    a=p.parse_args()
    records=json.loads(Path(a.input).read_text(encoding="utf-8"))
    result=profile(records)
    Path(a.out).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
