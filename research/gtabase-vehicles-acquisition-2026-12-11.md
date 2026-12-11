# GTABase vehicle acquisition — 2026-12-11

Status: PARTIAL. No full catalog reconciliation. Scope: Portuguese GTABase vehicle catalog.

## Source and counts
- Requested: https://www.gtabase.com/pt/gta-6/veiculos/
- Public search index: Portuguese catalog snapshot advertised 589, crawled approximately two weeks before collection; current live Portuguese count unknown.
- English GTABase catalog index advertised 599 on collection day; Portuguese parent index https://www.gtabase.com/pt/veiculos/ also advertised 599. Neither is a reconciled manifest.
- Direct catalog retrieval was inaccessible through the web tool; prior automated request returned HTTP 403. No retries using evasive mechanisms. Publicly indexed individual page excerpts supplied the factual batch. No authenticated or restricted pages accessed.

## Results
- Eight distinct source entries with individual page references, three base models and five named variants.
- Seven matched existing IDs; one new entry, Vapid Firebug Dominator.
- Zero duplicate source keys or URLs within this batch; full-catalog duplicate count unknown.
- Against the 589-entry snapshot: 581 entries not covered by this detailed batch (1.36%); against the 599-entry reference: 591 (1.34%). These are arithmetic gaps, not identified missing records. Existing GTABase labels are not counted as newly validated.
- Eight records with image permission unverified; no image URLs exposed in the excerpts used, zero images approved or copied; exact image count requiring permission unknown.
- Source-reported identifiers are not treated as independently verified game identifiers. Unknown fields are null. Registration prices are distinguished from sale values.
- Collection date is 2026-12-11 (day precision; exact time of index crawl unavailable).
- Data: data/gtabase-vehicles-acquisition.json; export: dist/exports/gtabase-vehicles-acquisition.json.
- Idempotent import: python scripts/import_gtabase_acquisition.py.
- Existing records and Peds preserved. No source images or editorial descriptions copied.

## Remaining
Obtain a permitted complete catalog manifest or authorized export from GTABase, then reconcile each entry by source URL or stable variant ID. Identify missing and duplicate entries individually. The indexed counts differ by ten and cannot establish the live count. The Work cloud browser is not available in this session. No commit/push until the user-specified coverage gate is satisfied.
