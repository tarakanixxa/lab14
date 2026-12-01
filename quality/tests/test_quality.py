import json, csv
from pathlib import Path
from jsonschema import validate
from rdflib import Graph
from quality.dedup import score_pair, choose_threshold, evaluate, merge_entities, unmerge

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/"quality/data/entities.json"

def records(): return json.loads(DATA.read_text(encoding="utf-8"))

def test_01_entities_are_nonempty():
    assert len(records()) > 0

def test_02_all_ids_present_and_unique():
    ids=[x["id"] for x in records()]
    assert all(ids) and len(ids)==len(set(ids))

def test_03_names_present():
    assert all(x.get("name","").strip() for x in records())

def test_04_types_are_allowed():
    allowed={"Equipment","Material","Process","Worker","Product"}
    assert all(x.get("type") in allowed for x in records())

def test_05_provenance_present():
    assert all(x.get("source") for x in records())

def test_06_updated_at_present():
    assert all(x.get("updated_at") for x in records())

def test_07_json_schema_valid():
    schema=json.loads((ROOT/"quality/schema.json").read_text(encoding="utf-8"))
    for item in records(): validate(item,schema)

def test_08_shacl_file_parses_as_turtle():
    g=Graph(); g.parse(ROOT/"quality/shapes.ttl",format="turtle")
    assert len(g) >= 10

def test_09_gold_pairs_have_100_and_split_50_50():
    with (ROOT/"quality/pairs_gold.csv").open(encoding="utf-8") as f: rows=list(csv.DictReader(f))
    assert len(rows)==100
    assert sum(x["split"]=="dev" for x in rows)==50
    assert sum(x["split"]=="test" for x in rows)==50

def test_10_different_entity_types_are_blocked():
    r={"left_name":"Сталь 45","right_name":"Сталь 45","left_type":"Material","right_type":"Equipment"}
    assert score_pair(r)==0

def test_11_threshold_selected_on_dev_and_test_scored():
    with (ROOT/"quality/pairs_gold.csv").open(encoding="utf-8") as f: rows=list(csv.DictReader(f))
    dev=[x for x in rows if x["split"]=="dev"]
    test=[x for x in rows if x["split"]=="test"]
    threshold=choose_threshold(dev)
    result=evaluate(test,threshold)
    assert 0 <= threshold <= 1 and result["tp"]+result["fp"]+result["fn"]+result["tn"]==50

def test_12_merge_preserves_provenance_and_unmerge():
    a={"id":"A","name":"Сталь 45","source":"doc-A"}
    b={"id":"B","name":"Сталь марки 45","source":"doc-B"}
    merged,snapshot=merge_entities(a,b)
    assert set(merged["provenance"])=={"doc-A","doc-B"}
    old_a,old_b=unmerge(snapshot)
    assert old_a==a and old_b==b
