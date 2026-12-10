"""Dependency-free build and strict validation of the schema keywords used in v1."""
import csv, json, re, shutil, datetime
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
def load(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))
def require(ok, msg):
    if not ok: raise ValueError(msg)
def validate(value, schema, path="$"):
    if "anyOf" in schema:
        for option in schema["anyOf"]:
            try:
                validate(value, option, path)
                return
            except ValueError: pass
        raise ValueError(path + ": no anyOf match")
    kinds = {"object":dict,"array":list,"string":str,"null":type(None)}
    types = schema.get("type")
    if types:
        require(any(isinstance(value,kinds[t]) for t in ([types] if isinstance(types,str) else types)),path+": type")
    if "const" in schema: require(value == schema["const"],path+": const")
    if "enum" in schema: require(value in schema["enum"],path+": enum")
    if isinstance(value,dict):
        props=schema.get("properties",{})
        require(set(schema.get("required",[])) <= value.keys(),path+": missing fields")
        if schema.get("additionalProperties") is False: require(value.keys() <= props.keys(),path+": extra fields")
        for k,v in value.items():
            if k in props: validate(v,props[k],path+"."+k)
    if isinstance(value,list):
        require(len(value)>=schema.get("minItems",0),path+": minItems")
        for i,v in enumerate(value): validate(v,schema.get("items",{}),path+"."+str(i))
    if isinstance(value,str):
        require(len(value)>=schema.get("minLength",0),path+": minLength")
        if "pattern" in schema: require(re.search(schema["pattern"],value) is not None,path+": pattern")
ALLOWED={"www.rockstargames.com","rockstargames.com","github.com","rage.tools"}
def public_url(url):
    p=urlsplit(url)
    require(p.scheme=="https" and p.hostname in ALLOWED and not p.username and not p.password and not p.query and not p.fragment and not p.port,"Unapproved source URL: "+url)
def evidence(items):
    for e in items:
        public_url(e["url"])
        require(e["level"]!="unverified","Unverified evidence")
        datetime.date.fromisoformat(e["accessedAt"])
def build():
    data=load("data/entities.json"); validate(data,load("schema/entities-v1.2.json"))
    refs=load("data/references.json"); seen=set()
    for r in data["records"]:
        require(r["id"]==r["category"]+"/"+r["slug"] and r["id"] not in seen,"Duplicate or inconsistent ID")
        seen.add(r["id"])
        require(r["evidenceLevel"]!="unverified" and r["presence"]["status"]!="unverified","Unverified release entry")
        ev=r["presence"]["evidence"]; evidence(ev)
        require((r["category"]=="characters") == (r["pedKind"] is not None),"Ped kind must be set only for Peds")
        if r["pedKind"] is not None:
            require(any("pedKind" in e["supports"] for e in ev),"Missing ped kind evidence")
        record_type=r["recordType"]
        if record_type=="named-character":
            require(r["category"]=="characters" and r["pedKind"]=="character","Named character classification mismatch")
            require(r["presence"]["status"] in ("officially-depicted","officially-credited"),"Named character requires official depiction or credit")
        elif record_type=="observed-npc":
            require(r["category"]=="characters" and r["pedKind"]=="npc" and r["presence"]["status"]=="observed","Observed NPC classification mismatch")
        elif record_type=="observed-animal":
            require(r["category"]=="characters" and r["pedKind"]=="animal" and r["presence"]["status"]=="observed","Observed animal classification mismatch")
        elif record_type=="technical-ped-model":
            require(r["category"]=="characters" and r["technicalIdentification"] is not None,"Technical ped model requires technical evidence")
            require(r["internalName"] is not None or r["hash"] is not None,"Technical ped model requires a confirmed identifier")
            require(any(k in e["supports"] for e in r["technicalIdentification"]["evidence"] for k in ("internalName","hash")),"Technical identifier lacks field-level evidence")
        require(any("recordType" in e["supports"] for e in ev),"Missing record type provenance")
        if r["gameClass"] is not None:
            require(r["category"] in ("vehicles","weapons") and any("gameClass" in e["supports"] for e in ev),"Missing game class evidence")
        if r["category"]=="weapons":
            require(r["gameClass"] is not None,"Weapons require a verified in-game class")
            require(r["evidenceLevel"] in ("official","community-corroborated"),"Unverified weapon")
        for field in ("displayName","presence"):
            require(any(field in e["supports"] and e["level"]==r["evidenceLevel"] for e in ev),"Missing "+field+" evidence")
        if r["evidenceLevel"]=="official": require(all(e["url"].startswith("https://www.rockstargames.com/") for e in ev),"Official source must be Rockstar")
        technical=r["technicalIdentification"]; compatibility=r["toolCompatibility"]
        if technical: evidence(technical["evidence"])
        if compatibility:
            evidence(compatibility["evidence"])
            require(any("toolCompatibility" in e["supports"] for e in compatibility["evidence"]),"Missing compatibility evidence")
        for field in ("internalName","hash","gameVersion","availability"):
            if r[field] is not None: require(technical and any(field in e["supports"] for e in technical["evidence"]),"Unsupported "+field)
        if r["aliases"]: require(any("aliases" in e["supports"] for e in ev),"Unsupported aliases")
    for ref in refs:
        require(set(ref)=={"name","url","note","accessedAt","rights"},"Invalid reference fields")
        public_url(ref["url"]); datetime.date.fromisoformat(ref["accessedAt"])
    # Defense in depth only; human provenance review remains mandatory.
    private=re.compile(r"discord\.com/channels|discordapp\.com/attachments|-----BEGIN .*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_|AKIA[A-Z0-9]{16}|https?://(?:localhost|127\.0\.0\.1)",re.I)
    require(not private.search(json.dumps([data,refs])),"Possible private material")
    out=ROOT/"dist"; out.mkdir(exist_ok=True)
    for f in ("index.html","style.css","app.js"): shutil.copyfile(ROOT/"site"/f,out/f)
    for folder in ("data","exports","schema"): (out/folder).mkdir(exist_ok=True)
    for f in ("entities.json","references.json"): shutil.copyfile(ROOT/"data"/f,out/"data"/f)
    shutil.copyfile(ROOT/"schema/entities-v1.2.json",out/"schema/entities-v1.2.json")
    shutil.copyfile(ROOT/"data/entities.json",out/"exports/entities.json")
    fields=list(load("schema/entities-v1.2.json")["properties"]["records"]["items"]["properties"])
    with (out/"exports/entities.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for r in data["records"]:
            w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else ("'"+v if isinstance(v,str) and v.startswith(("=","+","-","@")) else v) for k,v in r.items()})
    (out/".nojekyll").touch()
    for slug,cat in (("peds","characters"),("vehicles","vehicles"),("weapons","weapons")):
        rows=[r for r in data["records"] if r["category"]==cat]
        (out/"exports"/(slug+".json")).write_text(json.dumps({"schemaVersion":data["schemaVersion"],"records":rows},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        with (out/"exports"/(slug+".csv")).open("w",encoding="utf-8",newline="") as f:
            w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
            for r in rows:
                w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else ("'"+v if isinstance(v,str) and v.startswith(("=","+","-","@")) else v) for k,v in r.items()})
    print(f"PASS schema, IDs, field provenance, public URL policy, private-data pattern scan, build: {len(seen)} entities; {len(refs)} references")
if __name__=="__main__": build()
