"""Acquire separately licensed GTA 6 Databank vehicle data, not GTABase.
Use documented public API; stop detail acquisition at access/rate errors.
"""
import collections, datetime, json, re, time, unicodedata
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen
from urllib.error import HTTPError, URLError

ROOT=Path(__file__).resolve().parents[1]
API="https://gta6databank.com/api/v1/groups/vehicles"
OUT=ROOT/"data"/"databank-vehicles-acquisition.json"
REPORT=ROOT/"research"/"databank-vehicles-reconciliation.json"
def get(url):
    parsed=urlsplit(url)
    assert parsed.scheme=="https" and parsed.netloc=="gta6databank.com" and parsed.path.startswith("/api/v1/")
    with urlopen(url,timeout=12) as response:
        return json.load(response)
def normalize(s):
    return " ".join(re.findall(r"[a-z0-9]+",unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower()))
def write(path,data):
    temp=path.with_suffix(".tmp")
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    temp.replace(path)
def main():
    d=get(API)
    assert "CC BY-SA 4.0" in d["license"]
    rows=d["entities"]; advertised=d["group"]["count"]
    assert len(rows)==advertised
    keys=collections.Counter(r["id"] for r in rows)
    assert all(v==1 for v in keys.values())
    old={}
    if OUT.exists():
        previous=json.loads(OUT.read_text(encoding="utf-8"))
        old={r["sourceId"]:r for r in previous["records"] if r["detailStatus"]=="retrieved"}
    records=[]
    for r in rows:
        records.append(old.get(r["id"],{
            "sourceId":r["id"],"name":r["name"],"manufacturer":None,"category":None,
            "aliases":r.get("aliases",[]),"sourceReportedConfirmed":r.get("confirmed"),
            "realWorldCounterpart":r.get("realWorldMatch"),"sourceUrl":r["url"],"apiUrl":r["api"],
            "upstreamSourceUrl":None,"upstreamSourceName":None,"factsUnscoped":[],
            "statistics":None,"price":None,"variantOf":None,"imageReferences":[],
            "imageLicensingStatus":"not-provided; reuse not authorized by API",
            "collectedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "detailStatus":"pending"}))
    payload={"source":"GTA 6 Databank","sourceCatalog":d["group"]["url"],"api":API,
      "license":d["license"],"attribution":d["attribution"],"advertisedCount":advertised,
      "changes":"Selected factual fields, original summaries omitted, game scopes preserved, unknown values null. Separate CC BY-SA 4.0 acquisition; not GTABase coverage.",
      "records":records}
    write(OUT,payload)
    print(f"Saved {len(records)} compact rows; starting detail lookups",flush=True)
    blocked=None
    for i,r in enumerate(records):
        if r["detailStatus"]=="retrieved": continue
        if blocked: break
        try:
            result=get(r["apiUrl"])
            assert "CC BY-SA 4.0" in result["license"]
            e=result["entity"]; assert e["id"]==r["sourceId"]
            f={x["key"]:x["value"] for x in e.get("facts",[])}
            # Explicitly preserve raw game scope rather than treating earlier-game data as VI facts.
            r.update(manufacturer=f.get("manufacturer"),category=f.get("class"),
                upstreamSourceUrl=e.get("sourceUrl"),upstreamSourceName=e.get("sourceName"),
                factsUnscoped=[x for x in e.get("facts",[]) if x["key"] in
                    {"class","purpose","capacity","manufacturer","make_year","price","variants","lineup"}],
                detailStatus="retrieved",collectedAt=datetime.datetime.now(datetime.timezone.utc).isoformat())
        except HTTPError as ex:
            r["detailStatus"]=f"HTTP {ex.code}"
            if ex.code in (401,403,429) or ex.code>=500: blocked=r["detailStatus"]
        except (URLError,TimeoutError) as ex:
            r["detailStatus"]=type(ex).__name__; blocked=r["detailStatus"]
        if (i+1)%10==0 or blocked: 
            write(OUT,payload); print(f"Detail progress {i+1}/{len(records)}",flush=True)
        time.sleep(.20)
    write(OUT,payload)
    existing=json.loads((ROOT/"data/entities.json").read_text(encoding="utf-8"))["records"]
    names=collections.defaultdict(list)
    for r in existing:
        if r["category"]=="vehicles": names[normalize(r["displayName"])].append(r["id"])
    matches=[]; unmatched=[]
    for r in records:
        n=normalize(r["name"]); hits=names[n]
        if not hits and r["manufacturer"]:
            hits=names[normalize(r["manufacturer"]+" "+r["name"])]
        if hits: matches.append({"sourceId":r["sourceId"],"candidateIds":hits})
        else: unmatched.append({"sourceId":r["sourceId"],"name":r["name"],"sourceUrl":r["sourceUrl"]})
    duplicate_names={k:v for k,v in collections.Counter(normalize(r["name"]) for r in records).items() if v>1}
    report={"source":payload["source"],"license":payload["license"],"attribution":payload["attribution"],
        "advertised":advertised,"collected":len(records),"missingSourceIds":[],"duplicateIds":0,
        "duplicateNormalizedNames":duplicate_names,"detailStatuses":dict(collections.Counter(r["detailStatus"] for r in records)),
        "manufacturerPresent":sum(bool(r["manufacturer"]) for r in records),"categoryPresent":sum(bool(r["category"]) for r in records),
        "upstreamUrlPresent":sum(bool(r["upstreamSourceUrl"]) for r in records),
        "imageUrls":0,"authorizedImages":0,"blocked":blocked,
        "candidateMatches":matches,"unmatchedCandidates":unmatched,
        "warning":"Names only; not a verified equivalence or GTABase manifest. No automatic merge. Category and facts may refer to earlier GTA games."}
    write(REPORT,report)
    print(json.dumps({k:v for k,v in report.items() if k not in ("candidateMatches","unmatchedCandidates")},ensure_ascii=True))
    print(f"Candidate matches {len(matches)}; unmatched {len(unmatched)}",flush=True)
if __name__=="__main__": main()
