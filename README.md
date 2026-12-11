# Vanta Database

Independent, evidence-first GTA VI metadata catalog. Version 0.2.0 is a private review MVP, not a complete asset database.

## Run locally
Requires Python 3.10+ and a modern browser. No package installs.
```sh
python scripts/build.py
python -m http.server 8000 --bind 127.0.0.1 --directory dist
```
Open http://127.0.0.1:8000/. Stable detail links use hash routing (for example, #/peds/jason-duval (legacy #/entity/characters/jason-duval still works)). The catalog ID is not an in-game identifier. Exports are at exports/entities.json and exports/entities.csv.

Run browser checks with `python scripts/browser_test.py` (Chrome and an already installed websocket-client are required; no install is performed).

## Data
- `data/entities.json`: audited source records; `schema/entities-v1.3.json`: versioned JSON Schema.
- `data/references.json`: link-only technical index, not evidence of game entities.
- Official depiction and official cast credit are distinct evidence statuses. Neither proves a model name, hash, runtime availability or tool support. Unknown fields are null. Record types distinguish named characters, observed NPCs, observed animals and technical ped models.
- Three first-version catalogs: Peds (#/peds), Vehicles (#/vehicles), Weapons (#/weapons). Each has its own route, search, evidence filter, and ped type or in-game class filter.
- Peds includes characters, NPCs and animals when supported. The seven existing character IDs are unchanged; eight named cast characters have been added. All 15 are named-character records. NPCs, animals and technical ped models have no audited entries yet; a cast credit or screenshot label does not establish a runtime model.
- Vehicles contains 301 records (six official media labels, fifteen two-publisher community labels, and 280 single-source catalog labels). Weapons contains 75 single-source catalog labels. Neither is a verified technical inventory. Credit [Pleb Masters: VI](https://vi.plebmasters.de/) for the catalog labels and classes; repeated or ambiguous display labels are not treated as distinct technical models. Weapons covers fictional GTA VI items only: in-game name, class, identifier when verified, and provenance. No real-world weapon specifications, instructions, or operational guidance.
- Objects, clothing and locations remain reserved schema categories, not first-version catalogs.
- Per-catalog JSON and CSV exports are available under exports/peds.*, exports/vehicles.*, and exports/weapons.*; combined exports remain available.
- Native functions/namespaces: [Vanta Natives](https://github.com/VantaGTA6/natives). SixM integration is future work.
- Build fails closed on unverified records and explicitly separates single-source community listings from corroborated and official evidence. CSV serializes nested evidence as JSON; JSON is canonical.

## Deployment gate
Keep this repository private. No Pages workflow or publishing configuration is supplied. After owner approval, review the dataset and rights, then publish the generated dist directory using an explicitly approved Pages setup. Hash routes and relative assets work under a project subpath. No login, backend, tracking, or external requests at runtime except user-clicked links. The noindex directive is not access control.

## Rights
Independent project, not affiliated with Rockstar Games or Take-Two Interactive. Their trademarks and intellectual property remain theirs. No game files, artwork, private messages, or source prose are included. Third-party factual catalog labels are attributed. No blanket license is granted over third-party metadata. Original project code has no public license selected yet; owner approval is required before public release.

## Peds audit

See research/peds-audit-2026-12-10.md for the included batch, source locators, exclusions and remaining evidence gaps.
