"""Evidence-preserving reconciliation. No automatic cross-source merges.
Run from any directory; re-run produces the same identity decisions.
"""
import collections as C, datetime, hashlib, json, re, unicodedata, shutil
from pathlib import Path
from urllib.request import urlopen
import import_pleb_catalog as pleb

ROOT=Path(__file__).resolve().parents[1]
DAY="2026-12-11"
PURL="https://vi.plebmasters.de/vehicles"
GURL="https://www.gtabase.com/pt/gta-6/veiculos/"
TECH="https://raw.githubusercontent.com/DurtyFree/gta-vi-data-dumps/main/vehicles.json"
def read(p): return json.loads((ROOT/p).read_text(encoding="utf-8-sig"))
def write(p,x):
    target=ROOT/p; target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def norm(s):
    return " ".join(re.findall(r"[a-z0-9]+",unicodedata.normalize("NFKD",s or "").encode("ascii","ignore").decode().lower()))
def key(s):
    tokens=norm(s).split()
    # Reorder an explicitly labelled two-digit model year; no removal of variant tokens.
    years=[t for t in tokens if len(t)==2 and t.isdigit() and 30<=int(t)<=99]
    if len(years)==1: tokens.remove(years[0]); tokens.append(years[0])
    return " ".join(tokens)
def cat(s): return {"coupes":"coupe","suvs":"suv","sedans":"sedan","motorcycles":"bikes","boats":"watercraft","vans":"vans"}.get(norm(s),norm(s))
def main():
    canonical=read("data/entities.json"); old=canonical["records"]
    before={r["id"]:json.dumps(r,sort_keys=True,ensure_ascii=False) for r in old}
    gt=read("data/gtabase-vehicles-acquisition.json")
    gnew=[
      ("Buckingham GILF Windsor","Buckingham","Coupe","gilf-windsor","Windsor Drop",["Rolls-Royce Ghost","Rolls-Royce Dawn"],{"speed":6.0,"acceleration":6.9,"roadHandling":4.6,"offRoadHandling":4.4,"strength":3.0},"public detail page","GILF heading; MILF appears in body; same source URL, not a second model"),
      ("Benefactor Freddie's Dubsta","Benefactor","SUV","freddies-dubsta","Dubsta",["Mercedes-Benz G-Class"],{"speed":6.5,"acceleration":7.6,"roadHandling":3.9,"offRoadHandling":5.0,"strength":3.0},"public detail page",None),
      ("Declasse Caliente Picador","Declasse","Muscle","caliente-picador","Picador '72",["Chevrolet El Camino"],{"speed":6.6,"offRoadRating":369,"roadRating":549},"public search index; detail open failed",None),
      ("Benefactor Fatstaks Dubsta","Benefactor","SUV","fatstaks-dubsta","Dubsta",["Mercedes-Benz G-Class"],{"speed":6.2,"acceleration":7.2,"roadHandling":4.0,"offRoadHandling":4.4,"strength":3.0},"public detail page",None),
      ("Benefactor Gilded Dubsta","Benefactor","SUV","gilded-dubsta","Dubsta",["Mercedes-Benz G-Class"],{"speed":4.7,"acceleration":5.5,"roadHandling":3.9,"offRoadHandling":5.0,"strength":3.0},"public detail page",None),
      ("Benefactor Red Queen Dubsta","Benefactor","SUV","red-queen-dubsta","Dubsta",["Mercedes-Benz G-Class"],{"speed":4.7,"acceleration":5.5,"roadHandling":3.9,"offRoadHandling":5.0,"strength":3.0},"public search index; detail open failed",None),
      ("Buckingham Gold Scarab Windsor","Buckingham","Coupe","gold-scarab-windsor","Windsor Drop",["Rolls-Royce Ghost","Rolls-Royce Dawn"],{"speed":6.0,"acceleration":6.9,"roadHandling":4.6,"offRoadHandling":4.3,"strength":3.0},"public search index; detail open failed",None),
      ("Buckingham Bourbon Windsor","Buckingham","Coupe","bourbon-windsor","Windsor Drop",["Rolls-Royce Ghost","Rolls-Royce Dawn"],{"speed":7.3,"acceleration":7.3,"roadHandling":4.0,"offRoadHandling":4.6,"strength":4.8},"public detail page",None),
      ("Annis Yago's Elegy","Annis","Coupe","yagos-elegy","Elegy '90",["Nissan Skyline GT-R"],{},"public search index; detail open failed",None)]
    existing_names={norm(r["displayName"]):r["id"] for r in old if r["category"]=="vehicles"}
    known={r["sourceKey"] for r in gt["records"]}
    for name,make,cls,slug,base,real,stats,access,note in gnew:
        if slug in known: continue
        eid=existing_names.get(norm(name),"vehicles/gtabase-"+norm(name).replace(" ","-"))
        gt["records"].append({"name":name,"manufacturer":make,"category":cls,"sourceKey":slug,"entityId":eid,
           "variant":True,"baseModel":base,"sourceUrl":GURL+slug,"realWorldCounterparts":real,
           "registrationPriceUSD":None,"statistics":stats,"sourceReportedModelId":None,"sourceAccess":access,
           "imageReferences":[],"imageLicensingStatus":"permission-unverified","collectedAt":DAY,
           "description":"Community-listed named variant of "+base+".","notes":note})
    write("data/gtabase-vehicles-acquisition.json",gt)
    from import_gtabase_acquisition import main as import_gt
    import_gt()
    canonical=read("data/entities.json")
    vehicles=[r for r in canonical["records"] if r["category"]=="vehicles"]
    current={r["id"]:r for r in canonical["records"]}
    assert all(json.dumps(current[k],sort_keys=True,ensure_ascii=False)==v for k,v in before.items())
    recovery_file=ROOT/"research/vehicles-recovery-added.json"
    prev_added={r["id"] for r in read("research/vehicles-recovery-added.json")["addedCanonicalRecords"]} if recovery_file.exists() else set()
    added=[r for r in vehicles if r["id"] not in before or r["id"] in prev_added]
    baseline_count=len(vehicles)-len(added)
    # Prior 302 unique display triples plus observed repeated cards. Occurrence IDs are local, not runtime IDs.
    repeated={("Other","","Trailer"):16,("Other","","Freight Train"):5,("Other","","Boat Trailer"):5,
              ("Other","HVY","Trailer"):2,("Other","Whiffler","Bus"):2}
    p_rows=[]
    for line in pleb.VEHICLES.splitlines():
        cls,make,model=line.split("|")
        for i in range(repeated.get((cls,make,model),1)):
            p_rows.append({"sourceId":"pleb-card-"+str(len(p_rows)+1).zfill(3),"name":pleb.name_for(make,model),
              "modelLabel":model,"manufacturer":make or None,"category":cls,"sourceUrl":PURL,
              "occurrence":i+1,"sameLabelCount":repeated.get((cls,make,model),1),
              "identityStatus":"indistinguishable card; runtime mapping pending" if (cls,make,model) in repeated else "display label only"})
    assert len(p_rows)==327, len(p_rows)
    # Explicitly linked public companion metadata export, not a copy of game assets.
    with urlopen(TECH,timeout=15) as resp:
        raw=resp.read(); tech=json.loads(raw); status=resp.status
    assert status==200 and len(tech)==327
    t_rows=[{"sourceId":"pleb-model-"+str(r["Hash"]),"modelName":r.get("Name"),"hash":r["Hash"],
             "categoryCode":r.get("VehicleClass"),"typeCode":r.get("Type"),"sourceUrl":TECH,
             "identityStatus":"source-reported identifier; display mapping unverified"} for r in tech]
    assert len({r["sourceId"] for r in t_rows})==327
    db=read("data/databank-vehicles-acquisition.json")
    d_rows=db["records"]; assert len(d_rows)==275
    vindex=C.defaultdict(set); pindex=C.defaultdict(set); models=C.defaultdict(set); vmake={}
    for p in p_rows: pindex[key(p["name"])].add(p["sourceId"])
    for v in vehicles: vindex[key(v["displayName"])].add(v["id"])
    for p in p_rows:
        for eid in vindex[key(p["name"])]:
            vmake.setdefault(eid,set()).add(p["manufacturer"] or "")
            models[key(p["modelLabel"])].add(eid)
    def candidates(r):
        n=r["name"]; make=r.get("manufacturer")
        names={key(n)}
        if make and not norm(n).startswith(norm(make)+" "): names.add(key(make+" "+n))
        # Model label matches are weaker and never automatically merged.
        exact=set().union(*(vindex[k] for k in names))
        weak=models[key(n)]-exact
        aliases=set().union(*(vindex[key(a)] for a in r.get("aliases",[])))-exact-weak
        return sorted(exact),sorted(weak),sorted(aliases)
    links=[]; conflicts=[]; unmatched=[]; variants=[]
    covered=set()
    for r in d_rows:
        e,w,a=candidates(r); hits=e or w or a
        covered.update(hits)
        level="full-label-candidate" if e else "model-label-candidate" if w else "alias-candidate" if a else "unmatched"
        link={"sourceId":r["sourceId"],"name":r["name"],"sourceUrl":r["sourceUrl"],"status":level,
              "exactCandidates":e,"modelCandidates":w,"aliasCandidates":a}
        links.append(link)
        if not hits: unmatched.append(link)
        if len(hits)>1: conflicts.append({**link,"kind":"multiple-candidates"})
        for eid in hits:
            v=current[eid]; make=r.get("manufacturer"); known_makes=vmake.get(eid,set())-{""}
            if make and known_makes and norm(make) not in {norm(m) for m in known_makes}:
                conflicts.append({**link,"kind":"manufacturer-differs","entityId":eid,"vanta":sorted(known_makes),"source":make})
            if r.get("category") and v.get("gameClass") and cat(r["category"])!=cat(v["gameClass"]):
                conflicts.append({**link,"kind":"class-or-game-scope-differs","entityId":eid,"vanta":v["gameClass"],"source":r["category"]})
            if norm(r["name"])!=norm(v["displayName"]):
                conflicts.append({**link,"kind":"name-format-differs","entityId":eid,"vanta":v["displayName"]})
        for f in r.get("factsUnscoped",[]):
            if f["key"] in ("variants","lineup"): variants.append({"sourceId":r["sourceId"],"sourceUrl":r["sourceUrl"],"field":f["key"],"value":f["value"],"scope":"not necessarily GTA VI"})
    for r in gt["records"]:
        if r.get("variant"): variants.append({"sourceId":r["sourceKey"],"sourceUrl":r["sourceUrl"],"field":"baseModel","value":r["baseModel"],"scope":"GTA VI source-reported"})
    plinks=[{"sourceId":r["sourceId"],"name":r["name"],"category":r["category"],
      "candidateIds":sorted(vindex[key(r["name"])]),"sameLabelCount":r["sameLabelCount"],
      "categoryCandidates":[eid for eid in sorted(vindex[key(r["name"])]) if cat(current[eid]["gameClass"])==cat(r["category"])]} for r in p_rows]
    # Match technical names only to exact normalized labels, without guessing from similar strings.
    tlinks=[{"sourceId":r["sourceId"],"candidateIds":sorted(models[key(r["modelName"])]|vindex[key(r["modelName"])]) if r["modelName"] else []} for r in t_rows]
    gtlinks=[{"sourceId":r["sourceKey"],"entityId":r["entityId"],"plebCandidates":sorted(pindex[key(r["name"])]),
              "basePlebCandidates":sorted({p["sourceId"] for p in p_rows if r.get("baseModel") and key(p["modelLabel"])==key(r["baseModel"])})} for r in gt["records"]]
    image_by_slug={s:"https://www.gtabase.com/images/gta-6/vehicles/standouts/"+s+".jpg" for s in ("gilf-windsor","freddies-dubsta","gilded-dubsta","fatstaks-dubsta","bourbon-windsor")}
    image_opened={"gilf-windsor","freddies-dubsta","gilded-dubsta"}
    g_by_id=C.defaultdict(list)
    for r in gt["records"]: g_by_id[r["entityId"]].append(r)
    images=[]
    for v in vehicles:
        refs=[]
        for r in g_by_id[v["id"]]:
            refs.append({"sourcePage":r["sourceUrl"],"imageUrl":image_by_slug.get(r["sourceKey"]),
                         "attribution":"GTA Base / rights holder not verified","license":"not authorized","status":"image opened; not imported" if r["sourceKey"] in image_opened else "image URL from page; image open failed" if r["sourceKey"] in image_by_slug else "URL not verified"})
        for e in v["presence"]["evidence"]:
            if not any(x["sourcePage"]==e["url"] for x in refs):
                refs.append({"sourcePage":e["url"],"imageUrl":None,"license":"unknown","status":"image not individually verified","attribution":None})
        images.append({"entityId":v["id"],"name":v["displayName"],"references":refs,"importedFiles":[]})
    report={"status":"partial","date":DAY,"canonicalCount":len(vehicles),"baselineCount":baseline_count,"addedCount":len(added),
      "databank":{"advertised":275,"collected":len(d_rows),"details":sum(r["detailStatus"]=="retrieved" for r in d_rows),
         "matchesByType":dict(C.Counter(l["status"] for l in links)),"uniqueVantaCandidates":len(covered),
         "unmatchedVantaIds":[v["id"] for v in vehicles if v["id"] not in covered],
         "missingManufacturer":sum(not r["manufacturer"] for r in d_rows),"missingCategory":sum(not r["category"] for r in d_rows),
         "unmatchedSourceConfirmed":sum(bool(r["sourceReportedConfirmed"]) for r in d_rows if r["sourceId"] in {l["sourceId"] for l in unmatched}),
         "unmatchedBaselineVantaCount":sum(v["id"] not in covered and v["id"] not in {r["id"] for r in added} for v in vehicles),
         "duplicateNormalizedNames":{k:n for k,n in C.Counter(key(r["name"]) for r in d_rows).items() if n>1}},
      "pleb":{"advertisedCards":327,"observedCards":len(p_rows),"distinctLabelTriples":302,"repeatedExtraCards":25,
         "cardsWithLabelCandidate":sum(bool(l["candidateIds"]) for l in plinks),
         "cardsWithClassCandidate":sum(bool(l["categoryCandidates"]) for l in plinks),
         "technicalCount":len(t_rows),"technicalDistinctIds":327,"technicalWithLabelCandidate":sum(bool(l["candidateIds"]) for l in tlinks),
         "technicalWithoutLabelCandidate":sum(not l["candidateIds"] for l in tlinks),"technicalSource":TECH,"technicalSHA256":hashlib.sha256(raw).hexdigest(),
         "technicalLicense":"no explicit license found; factual audit only; public export expressly linked by Pleb; not independently verified"},
      "gtabase":{"advertisedPortugueseIndexed":589,"advertisedEnglishIndexed":599,"detailedRecords":len(gt["records"]),
         "newAccessibleDetailPages":5,"newIndexedOnlyPages":4,"fullCatalogStatus":"web open inaccessible; prior HTTP 403; no bypass",
         "coverageReference599":len(gt["records"])/599,"previousLabelEvidenceNotFullReconciliation":True},
      "images":{"sourceLinkedUrls":len(image_by_slug),"verifiedUrls":len(image_opened),"authorized":0,"imported":0,"canonicalRecordsWithManifest":len(images),
         "pleb":"site prohibits bulk copying pictures","databank":"API excludes images; no reuse license",
         "alternative":"Commons GTA VI category checked; no matching licensed in-game vehicle images verified"},
      "conflicts":len(conflicts),"variantReferences":len(variants),"canonicalMissingClassIds":[v["id"] for v in vehicles if not v["gameClass"]],
      "canonicalDuplicateLabels":{k:n for k,n in C.Counter(key(v["displayName"]) for v in vehicles).items() if n>1}}
    write("data/pleb-vehicles-observations.json",{"source":PURL,"attribution":"Pleb Masters: VI","cards":p_rows,"technicalSource":TECH,"technicalRecords":t_rows,"note":"Separate inventories, no inferred card-to-hash correspondence. Technical source lacks explicit license; review before redistribution."})
    write("research/vehicles-recovery-coverage.json",report)
    write("research/vehicles-recovery-conflicts.json",{"databankLinks":links,"databankUnmatched":unmatched,"conflicts":conflicts,"variants":variants,"plebLinks":plinks,"technicalLinks":tlinks,"gtabaseLinks":gtlinks,"notes":["Candidates are not verified identity.","Same display names are preserved. Category conflicts can be game-scope differences."]})
    write("research/vehicles-recovery-added.json",{"addedCanonicalRecords":added,"unmatchedDatabankCandidates":unmatched,"unmatchedPlebCards":[l for l in plinks if not l["candidateIds"]],"plebTechnicalUnmapped":[l for l in tlinks if not l["candidateIds"]]})
    write("data/vehicles-image-manifest.json",{"records":images,"databankSourceRecords":[{"sourceId":r["sourceId"],"sourcePage":r["sourceUrl"],"imageUrl":None,"status":"not provided by API","imported":False} for r in d_rows],"plebSourceRecords":[{"sourceId":r["sourceId"],"sourcePage":PURL,"imageUrl":None,"status":"individual URL not verified; bulk copying prohibited","imported":False} for r in p_rows],"summary":report["images"]})
    write("data/vehicles-consolidated.json",{"status":"partial","canonicalVehicles":vehicles,"sourceCollections":{"gtabase":gt,"pleb":{"source":PURL,"cards":p_rows,"technicalRecords":t_rows,"technicalSource":TECH},"databank":db},"candidateLinks":{"databank":links,"pleb":plinks,"technical":tlinks,"gtabase":gtlinks},"coverage":report,"licenseNotice":"Databank-derived records and reconciliation involving them: CC BY-SA 4.0, attribution and source URLs retained; no blanket license for other sources. Technical Pleb export has no explicit license; local audit only."})
    print(json.dumps(report,ensure_ascii=True,indent=2))
    print("Added:",[(r["id"],r["displayName"]) for r in added])
if __name__=="__main__":main()
