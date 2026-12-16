# Vanta Database

Independent, evidence-first GTA VI metadata catalog. Version 0.2.0 is an early public MVP, not a complete asset database.

**Community:** join the Vanta Discord at https://discord.gg/kn4qXazS9N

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

## Hosting
No Pages workflow is supplied yet. The generated `dist` directory is a static site: hash routes and relative assets work under a project subpath. No login, backend, tracking, or external requests at runtime except user-clicked links.

## Rights
Independent project, not affiliated with Rockstar Games or Take-Two Interactive. Their trademarks and intellectual property remain theirs. No game files, artwork, private messages, or source prose are included.

- Project code (scripts, site, schema): [MIT](LICENSE).
- Third-party catalog labels keep their sources' terms and are credited below; no blanket license is granted over them. Databank-derived labels and mappings are under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Credits
- [Rockstar Games](https://www.rockstargames.com/VI): official credits and media titles (factual labels only).
- [Pleb Masters: VI](https://vi.plebmasters.de/): vehicle and weapon catalog labels and classes.
- [GTABase](https://www.gtabase.com/gta-6/): vehicle and weapon labels and classes.
- [GTA 6 Databank](https://gta6databank.com/), with data from the [GTA Wiki](https://gta.fandom.com/), Wikipedia contributors and [gtadb.org](https://gtadb.org/): vehicle labels and mappings (CC BY-SA 4.0).
- Full source matrix and limits: [PROVENANCE.md](PROVENANCE.md).

## Peds audit

See research/peds-audit-2026-12-10.md for the included batch, source locators, exclusions and remaining evidence gaps.
