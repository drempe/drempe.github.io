# Pedernales water chemistry atlas

Live page: https://drempe.github.io/groundwater-dashboard/

The dashboard uses the supplied processed **Geochemistry_Master_Database.xlsx** main sheet. The original workbook is read without modification and is not uploaded. Separate blank and replicate sheets are not additional environmental samples. The earlier local raw-data reconstruction is not used in this publication.

The publication cohort requires a reported charge-balance error within ±10%, complete major-ion inputs, and recalculated error within ±10%. Explicit `<LOD` ion inputs contribute zero for this balance check only. Missing and `removed` ions hold back a record. The [audit](data-audit.md) documents the formula, assumptions, exclusions and counts. This verifies ion balance, not independent approval of every measurement or drinking-water compliance.

The current derived dataset contains 376 site/date records across 40 sites (34 mapped), 50 measurements, 11,830 exact numeric values and 4,822 qualified values. `<LOD` and `>LOD` remain text and do not enter numeric statistics. Removed measurements are omitted. There is one selector entry per analyte, using aqueous mg/L or µg/L and separate units for bacteria, isotopes and field measurements. Date filters use collection dates; analysis dates are result-specific. CSV exports include source cells, units, qualifiers, charge balance and coordinate provenance.

Map points use workbook coordinates. EC CS longitude is corrected from east to west for Texas display; the source sign remains in the export. Six unlocated sites remain accessible through the site menu. The approximate divide and published bedrock geology are retained, with sources and limitations described in the app and `geography-notes.md`.

Regenerate the derived assets (requires Python and openpyxl):

```sh
python3 scripts/import_master_database.py /path/to/Geochemistry_Master_Database.xlsx
python3 scripts/validate_publication.py /path/to/Geochemistry_Master_Database.xlsx
node scripts/check_statistics.cjs
```

Serve this directory with any static HTTP server. No build step or API key is required. Leaflet 1.9.4 and provider attributions are retained. Deploy only the explicit dashboard asset list; never publish the source workbook, `scratch/`, `reconstruction/`, or other private research materials. Updating this directory on GitHub Pages preserves the other projects in the repository.
