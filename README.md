# Vanta Database

Independent, evidence-first GTA VI metadata catalog. Version 0.1.0 is a private review MVP, not a complete asset database.

## Run locally
Requires Python 3.10+ and a modern browser. No package installs.
```sh
python scripts/build.py
python -m http.server 8000 --bind 127.0.0.1 --directory dist
```
Open http://127.0.0.1:8000/. Stable detail links use hash routing (for example, #/entity/characters/jason-duval). The catalog ID is not an in-game identifier. Exports are at exports/entities.json and exports/entities.csv.

Run browser checks with `python scripts/browser_test.py` (Chrome and an already installed websocket-client are required; no install is performed).

## Data
- `data/entities.json`: audited source records; `schema/entities-v1.json`: versioned JSON Schema.
- `data/references.json`: link-only technical index, not evidence of game entities.
- Official depiction confirms a character name and depiction, not a model name, hash, runtime availability or tool support. Unknown fields are null.
- Vehicles, objects, clothing and locations have no audited entries yet. Characters are not verified ped model assets.
- Native functions/namespaces: [Vanta Natives](https://github.com/VantaGTA6/natives). SixM integration is future work.
- Build fails closed on unverified records. CSV serializes nested evidence as JSON; JSON is canonical.

## Deployment gate
Keep this repository private. No Pages workflow or publishing configuration is supplied. After owner approval, review the dataset and rights, then publish the generated dist directory using an explicitly approved Pages setup. Hash routes and relative assets work under a project subpath. No login, backend, tracking, or external requests at runtime except user-clicked links. The noindex directive is not access control.

## Rights
Independent project, not affiliated with Rockstar Games or Take-Two Interactive. Their trademarks and intellectual property remain theirs. No game files, artwork, private messages, source prose, or third-party datasets are included. No blanket license is granted over third-party metadata. Original project code has no public license selected yet; owner approval is required before public release.
