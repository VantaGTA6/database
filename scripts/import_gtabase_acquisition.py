"""Import an explicitly partial, reviewed GTABase factual acquisition batch.
No network access; distinct source entries are identified by sourceKey.
"""
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
def load(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8-sig"))
def main():
    batch=load("data/gtabase-vehicles-acquisition.json")
    data=load("data/entities.json")
    records=data["records"]
    by_id={r["id"]:r for r in records}
    keys=set()
    urls=set()
    added=0
    assert batch["status"]=="partial"
    for row in batch["records"]:
        assert row["sourceKey"] not in keys and row["sourceUrl"] not in urls
        keys.add(row["sourceKey"])
        urls.add(row["sourceUrl"])
        url=urlsplit(row["sourceUrl"])
        assert url.scheme=="https" and url.netloc=="www.gtabase.com" and not url.query and not url.fragment
        assert row["imageReferences"]==[] and row["imageLicensingStatus"]=="permission-unverified"
        if row["entityId"] in by_id:
            assert by_id[row["entityId"]]["category"]=="vehicles"
            continue
        slug=row["entityId"].split("/",1)[1]
        record={"id":row["entityId"],"slug":slug,"category":"vehicles","displayName":row["name"],
          "aliases":[],"internalName":None,"hash":None,"gameVersion":None,"availability":None,
          "evidenceLevel":"community-listed","presence":{"status":"community-listed","evidence":[{
          "url":row["sourceUrl"],"accessedAt":row["collectedAt"],"level":"community-listed",
          "locator":row["name"]+" / "+row["category"]+" (indexed individual page)",
          "supports":["displayName","presence","recordType","gameClass"]}]},
          "technicalIdentification":None,"toolCompatibility":None,
          "rights":{"basis":"minimal-factual-metadata","note":"GTABase factual metadata; no media or editorial prose."},
          "pedKind":None,"gameClass":row["category"],"description":row["description"],"recordType":"community-catalog-label"}
        records.append(record)
        by_id[record["id"]]=record
        added+=1
    if added:
        (ROOT/"data/entities.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"PASS: {len(keys)} unique source entries, {added} added, {len(keys)-added} existing; source reconciliation incomplete")
if __name__=="__main__":
    main()
