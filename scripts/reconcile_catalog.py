"""Reconcile community labels. Never infer a game identifier or a GTA VI class from legacy data."""
import json, re, unicodedata
from collections import Counter
from pathlib import Path
from build import ROOT, build

def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8-sig"))

def save(name, data):
    (ROOT/name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

def key(s):
    return re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKD", s.lower()))

def link(r, url, name, day, note):
    refs=r.setdefault("communityReferences", [])
    if not any(x["url"]==url and x["locator"]==name for x in refs):
        refs.append(dict(url=url,locator=name,sourceType="community-reference",accessedAt=day,note=note))

def add(cat, slug, name, cls, url, day, note, desc):
    rid=cat+"/"+slug
    if rid in byid:
        r=byid[rid]
        assert r["displayName"]==name and r["presence"]["evidence"][0]["url"]==url
        return r
    fields=["displayName","presence","recordType"]
    if cls: fields.append("gameClass")
    ev=dict(url=url, accessedAt=day, level="community-listed", locator=name, supports=fields)
    r=dict(id=rid,slug=slug,category=cat,displayName=name,aliases=[],internalName=None,hash=None,
           gameVersion=None,availability=None,evidenceLevel="community-listed",
           presence=dict(status="community-listed",evidence=[ev]),technicalIdentification=None,
           toolCompatibility=None,rights=dict(basis="minimal-factual-metadata",note=note),
           pedKind=None,gameClass=cls,description=desc,recordType="community-catalog-label")
    records.append(r)
    byid[rid]=r
    return r

data=read("data/entities.json")
records=data["records"]
byid={r["id"]:r for r in records}
original=len(records)
vehicles=[r for r in records if r["category"]=="vehicles" and not r["slug"].startswith("databank-")]
weapons=[r for r in records if r["category"]=="weapons" and not r["slug"].startswith("recovery-")]
db=read("data/databank-vehicles-acquisition.json")
credit=db["attribution"]+" "+db["license"]+" Adaptation: normalized vehicle labels and catalog links only."
mapping={}
cards=read("data/pleb-vehicles-observations.json")["cards"]
pleb={}
for c in cards:
    candidates=[r for r in vehicles if key(r["displayName"])==key(c["name"]) and r["id"] not in pleb.values()]
    candidates.sort(key=lambda r:r["gameClass"]!=c["category"])
    assert candidates,c
    r=candidates[0]
    pleb[c["sourceId"]]=r["id"]
    if not any(e["url"]==c["sourceUrl"] for e in r["presence"]["evidence"]+r.get("communityReferences",[])):
        link(r,c["sourceUrl"],c["name"],"2026-12-12","Pleb Masters VI catalog label only.")
assert len(set(pleb.values()))==327
for x in read("data/gtabase-vehicles-acquisition.json")["records"]:
    r=byid[x["entityId"]]
    if not any(e["url"]==x["sourceUrl"] for e in r["presence"]["evidence"]):
        link(r,x["sourceUrl"],x["name"],x["collectedAt"],"GTABase individual listing, indexed title.")
# Independently checked existing labels in the public GTABase vehicle index.
reviewed="""progen-emerus pegassi-vitello bravado-gauntlet-hellfire piccia-furia pfister-comet-s2
grotti-itali-rsx nagasaki-sfb-1000 pfister-neon 96-pegassi-infernus albany-v-str invetero-coquette-d10
64-declasse-mamba-gt principe-alvino-v1 benefactor-schutzen coil-raiden declasse-vigero-zx-convertible
ocelot-jugular ubermacht-cypher principe-lectro dinka-double-t vapid-dominator-gt grotti-carbonizzare ascot-paragon""".split()
for slug in reviewed:
    r=byid.get("vehicles/"+slug)
    if not r:
        print("Unlinked index label",slug)
        continue
    link(r,"https://www.gtabase.com/gta-6/vehicles/",r["displayName"],"2026-12-12",
         "GTABase indexed vehicle list. Display label cross-check only.")
for x in db["records"]:
    name=x["name"]
    make=x["manufacturer"] or ""
    scoped=re.search(r"(?:^|; |- )([^;()]+?) \(GTA VI\)$",make)
    if scoped:
        make=scoped[1].strip()
    elif re.search(r"[(),;]",make):
        make=""
    label=name if not make or key(make) in key(name) or name.startswith("Unnamed") else make+" "+name
    sid=x["sourceId"]
    keys={key(label),key(name)}
    if sid=="vehicles/arcturus": keys.add("93dundrearyarcturus")
    if sid=="vehicles/albany-devanity-59": keys.add("59albanydevanity")
    matches=[r for r in vehicles if key(r["displayName"]) in keys]
    if not matches and sid!="vehicles/stanier":
        matches=[r for r in vehicles if re.sub("^[0-9]{2}","",key(r["displayName"])) in keys and re.match(r"^[’']\d\d ",r["displayName"])]
    if not matches:
        matches=[byid[pleb[c["sourceId"]]] for c in cards
                 if key(c["modelLabel"])==key(name) and (not make or key(c["manufacturer"] or "")==key(make) or
                 (name=="Airboat 09" and make=="Airgator Airboats"))]
    if len(matches)==1 and matches[0]["id"] not in mapping.values():
        r=matches[0]
        link(r,x["sourceUrl"],name,x["collectedAt"][:10],"Label match only. "+credit)
    else:
        r=add("vehicles","databank-"+sid.split("/")[1],label,None,x["sourceUrl"],x["collectedAt"][:10],credit,
              "GTA 6 Databank listing. Model identity and possible overlap with other catalog entries remain unverified.")
    mapping[sid]=r["id"]
assert len(set(mapping.values()))==275
batch=read("data/gtabase-weapons-labels.json")
aliases={"Duke Arms 556 Assault Rifle":"Duke 556","Duke Arms 1922":"Duke 1922",
         "Duke Arms Mustang .357":"Duke Mustang .357","Arras Bullhead Speargun":"Arras Bullhead",
         "Hawk & Little Morgan Revolver":"Hawk & Little Morgan","Arras Flasher (Flare Gun)":"Arras Flasher",
         "Heavy-Duty Blade (Machete)":"Machete"}
wm={}
for name,cls in batch["records"]:
    matches=[r for r in weapons if key(r["displayName"])==key(aliases.get(name,name))]
    assert len(matches)<=1
    if matches:
        r=matches[0]
        if not any(e["url"]==batch["source"] for e in r["presence"]["evidence"]):
            link(r,batch["source"],name,batch["accessedAt"],"GTABase fictional catalog label. Source class: "+cls)
    else:
        slug="recovery-"+re.sub("[^a-z0-9]+","-",name.lower()).strip("-")
        r=add("weapons",slug,name,cls,batch["source"],batch["accessedAt"],
              "GTABase indexed fictional item label and category only. No media or specifications.",
              "Community-listed GTA VI item. Internal identifier unverified.")
    wm[name]=r["id"]
assert len(set(wm.values()))==229
old=(ROOT/"data/entities.json").read_bytes()
try:
    save("data/entities.json",data)
    build()
except Exception:
    (ROOT/"data/entities.json").write_bytes(old)
    raise
# Snapshot current source coverage without changing historical acquisition reports.
def urls(r):
    return [e["url"] for e in r["presence"]["evidence"]+r.get("communityReferences",[])]

current=[r for r in records if r["category"]=="vehicles"]
pw=[r["id"] for r in records if "https://vi.plebmasters.de/weapons" in urls(r)]
assert len(pw)==75 and all(c["sourceUrl"] in urls(byid[pleb[c["sourceId"]]]) for c in cards)
assert all(x["sourceUrl"] in urls(byid[mapping[x["sourceId"]]]) for x in db["records"])
assert all(batch["source"] in urls(byid[rid]) for rid in wm.values())
gv=[r["id"] for r in current if any("gtabase.com/" in u for u in urls(r))]
candidate=[r["id"] for r in current if r["id"] in gv and any("Candidate name match only" in a["note"] and "gtabase.com/" in a["url"] for a in r.get("communityReferences",[]))]
coverage=dict(date="2026-12-12",status="partial",canonicalCount=len(current),
              gtabase=dict(advertised=599,linkedLabels=len(gv)-len(candidate),candidateOnly=candidate),
              pleb=dict(cards=len(pleb)),databank=dict(rows=len(mapping),separateLabels=sum("/databank-" in v for v in mapping.values())),
              car4="source unidentified")
manifest=read("data/vehicles-image-manifest.json")
known={x["entityId"] for x in manifest["records"]}
for r in current:
    if r["id"] not in known:
        manifest["records"].append(dict(entityId=r["id"],name=r["displayName"],references=[
            dict(sourcePage=u,imageUrl=None,license="unknown",status="no authorized image supplied",attribution=None) for u in urls(r)],importedFiles=[]))
assert {x["entityId"] for x in manifest["records"]}=={r["id"] for r in current}
manifest["summary"]["canonicalRecordsWithManifest"]=len(current)
save("data/vehicles-image-manifest.json",manifest)
con=read("data/vehicles-consolidated.json")
con.update(canonicalVehicles=current,coverage=coverage)
save("data/vehicles-consolidated.json",con)
save("research/catalog-links-2026-12-12.json",dict(coverage=coverage,plebVehicles=pleb,plebWeapons=pw,
     databankVehicles=mapping,gtabaseWeapons=wm,gtabaseVehiclesIncludingCandidates=gv))
print(coverage)

print("added",len(records)-original,Counter(r["category"] for r in records))
print("Databank separate labels",sum("/databank-" in v for v in mapping.values()))
