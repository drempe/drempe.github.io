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

## Presentation

The dashboard uses the supplied TexStyle HTML kit, inlined into the page with its official University brandbar and footer. The kit ZIP and standalone kit scripts are not published. App layout and data graphics use TexStyle tokens; geologic unit colors retain their scientific map legend. The header location is Texas Hill Country Field Station. The introductory copy, publication banner, overview counts and context section were removed at the owner’s request. The standalone publication audit and source cells remain available.

For future layout edits, change the small local source `scratch/texstyle-index.html` and regenerate `index.html` with the supplied kit’s `tools/inline.py`. The `scratch/` folder is excluded from deployment. The template references shared `app.js`, `styles.css` and Leaflet assets: the standalone-artifact checker reports these expected same-origin assets. All branding, navigation, width, labels and style-role checks pass.

Verified the interactive map, site statistics, analysis-date/source-cell tables, keyboard tab navigation and visible focus, 320 CSS pixel reflow and desktop layout. Numerical statistics and CSV checks pass. Native 200% browser zoom and reduced-motion preference switching were not exposed by the available preview controls; the page retains responsive layouts and reduced-motion CSS.
