"""Import authorized GTABase vehicle files by exact catalog slug or linked source filename."""
import sys, json, re
from pathlib import Path
from collections import defaultdict
from PIL import Image, ImageOps
from build import ROOT, build, load

manifest=load("data/vehicles-image-manifest.json")
names=defaultdict(set)
rows={r["entityId"]:r for r in manifest["records"]}
for rid,row in rows.items():
    names[rid.split("/")[1]].add(rid)
    for ref in row["references"]:
        if (ref.get("imageUrl") or "").startswith("https://www.gtabase.com/images/gta-6/vehicles/"):
            names[Path(ref["imageUrl"]).stem].add(rid)
for item in load("data/gtabase-vehicles-acquisition.json")["records"]:
    names[item["sourceKey"]].add(item["entityId"])
for path in Path(sys.argv[1]).rglob("*"):
    if path.suffix.lower() not in {".jpg",".jpeg",".webp",".png"} or not path.is_file(): continue
    ids=names.get(path.stem.lower(),set())
    if len(ids)!=1:
        print("Review filename",path.name)
        continue
    rid=next(iter(ids))
    assert re.fullmatch("vehicles/[a-z0-9-]+",rid)
    rel="media/"+rid+".webp"
    dest=ROOT/"site"/rel
    if dest.exists(): continue
    with Image.open(path) as src:
        if src.format not in ("JPEG","PNG","WEBP") or src.width*src.height>40000000: continue
        pic=ImageOps.exif_transpose(src).convert("RGB")
        pic.thumbnail((1600,1200))
        dest.parent.mkdir(exist_ok=True,parents=True)
        pic.save(dest,quality=91)
    rows[rid]["importedFiles"].append(rel)
    rows[rid]["imageCredit"]="GTABase.com"
    rows[rid]["sourceFilename"]=path.name
manifest["summary"]["imported"]=sum(len(r["importedFiles"]) for r in rows.values())
manifest["summary"]["authorized"]=manifest["summary"]["imported"]
(ROOT/"data/vehicles-image-manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
build()
