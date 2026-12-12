# Provenance and rights matrix

| Source | Use | Rights / limit |
| --- | --- | --- |
| Rockstar Games [official credits](https://www.rockstargames.com/VI/credits) and [official screenshots](https://www.rockstargames.com/VI/media/screenshots) | Officially credited named characters and seven specifically titled character screenshot entries | Minimal factual labels only; no screenshots, clips, images or biographies copied. IP retained by rights holders. |
| [Vanta Natives](https://github.com/VantaGTA6/natives) | Canonical link | No duplicate functions or namespaces. |
| [Lineup](https://github.com/TheAirborneCoder/Lineup), [OpenVI](https://github.com/TheoBIET/OpenVI), [RageTools](https://rage.tools/) | Project homepages, technical reference links | No execution, imports, compatibility assertions or endorsement; datasets not audited. |
| [Forge](https://forge.plebmasters.de/), [RAGE MP](https://wiki.rage.mp/wiki/Peds), [FiveM](https://docs.fivem.net/docs/game-references/ped-models/), [Tobii](https://www.buddyth.com/tobii), [GTABase](https://www.gtabase.com/gta-6/vehicles/) | Product UX study only: categories, search, lists and filters | No dataset, design, trademark, images or text copied. GTA V references do not establish GTA VI facts. |

Reviewed 2026-12-10. No runtime model identification, hashes, availability, tool compatibility or game version are established by the initial sources. No source is treated as a grant of license. Review every source and its terms before expanding or publishing.

## v0.2 scope migration

The seven existing official character records retain their IDs and sources. The pedKind character describes their official narrative character classification, not a verified model. No new vehicle, NPC, animal or weapon claims were added. Weapons requires evidence of the fictional in-game name and class; real-world weapon data is out of scope.

## Peds audit ? 2026-12-10

The Peds batch contains seven corrected officially depicted named characters and eight new officially credited named characters. It does not assert ambient NPC status, animal ped presence, model IDs, hashes or Explorer compatibility. Macca the Gator and Chunkee the Manatee are credited as in-universe TV-show characters; they are not treated as animal peds without evidence of world-entity presence. See research/peds-audit-2026-12-10.md.

## Vehicles editorial review - 2026-12-11

Six official Rockstar media/add-on labels are separate from fifteen ordinary-model labels selected from Pleb Masters VI and individual GTABase indexed page titles. The latter are community listings, not official confirmations. Pleb Masters and its associated JSON documentation are not independent evidence; GTABase's upstream provenance for each item has not been established. The complete GTABase pages could not be retrieved in this review; only the indexed titles/snippets were inspected. No mass data or assets were imported. Only minimal names and original descriptions are stored. Exact game class, internal name, hash, availability, version, compatibility and variant relationships are not asserted. No Standout variant was intentionally added. Ganado Retro Build and eight preliminary frame observations remain outside this dataset; Airboat 09 is a community listing, not a confirmation of the earlier trailer observation. Full model/variant coverage requires a permitted and auditable source.

## Pleb Masters VI catalog expansion - 2026-12-11

Source: https://vi.plebmasters.de/vehicles and https://vi.plebmasters.de/weapons. Single-source catalog facts (names, manufacturer in display label, class) are separate from earlier official and two-catalog entries. No images, guides, map data, source prose, technical identifiers or stats were copied. Source cards accessed via indexed public pages; direct request returned 403. Repeated indistinguishable labels are collapsed; full model/variant coverage is not established. The source explicitly excludes bulk copying pictures, guides and map data. Credit Pleb Masters: VI.

## Local reconciliation (2026-12-12)

Run python scripts/reconcile_catalog.py and python scripts/browser_test.py. Current mappings are in research/catalog-links-2026-12-12.json. Previous acquisition reports are historical. Review redistribution rights before publication.

- GTA 6 Databank, with data from the GTA Wiki (gta.fandom.com) and Wikipedia contributors, and gtadb.org and all contributors. [Terms](https://gta6databank.com/api/v1). Databank-derived labels and mappings are licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Normalized names and manufacturer fields. Omitted descriptions, media, statistics and cross-game class claims. 111 labels matched existing entries and 164 retain separate source identities. Model overlap remains possible.
- [Pleb Masters VI](https://vi.plebmasters.de/vehicles) and [item list](https://vi.plebmasters.de/weapons) cover 327 and 75 cards. Repeated labels retain occurrence IDs. No guides, pictures or maps imported.
- [GTABase vehicles](https://www.gtabase.com/gta-6/vehicles/) advertises 599 listings. 73 linked labels plus six candidates. Full acquisition pending permission due to explicit restriction on substantial vehicle database copying.
- [GTABase items](https://www.gtabase.com/gta-6/weapons/) matched 229 indexed fictional labels and classes including named variants. Parent relationships remain unverified. No images, specifications, real-world counterparts or descriptions imported.
- Car 4 remains unidentified. No new image reuse permission verified.
