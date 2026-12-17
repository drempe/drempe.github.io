# Geographic sources and limitations

The current dashboard maps **34 sites from coordinates reported in the supplied Geochemistry_Master_Database.xlsx main sheet** (H:I). Forty sites have screened data; six lack source coordinates and remain accessible through the site menu. Positional accuracy is unspecified. These coordinates replace the previous approximate thesis-marker locations; no prior marker approximation fills a missing master-table coordinate.

EC CS has longitude +98.1404638 in the workbook. Its Texas map display uses −98.1404638; the original positive longitude and correction note are retained in the CSV. The workbook is not edited. Unlocated sites are LT Well 1, UT Well 1, UT Well 2, 5747318 U, RCN NWW and DHBF. Source identifiers are kept distinct; for example 5747318 and 5747318 U are not merged.

## Published bedrock geology

Source: Brian Hunt, Hydrogeologic Data: Hamilton Pool and Reimers Ranch Source Water Protection Study in Western Travis County, Texas, Texas Data Repository, DOI [10.18738/T8/SF0BXT](https://doi.org/10.18738/T8/SF0BXT), version 7.1 metadata accessed 2026-11-13. Repository metadata identifies CC0 1.0. The Phase 2 report is the 2023 report cited by the thesis.

The original `Geology_bedrock_units_2023` layer was read from the published `HamiltonPool_geologicmap.lpkx` in `Geology_v3_2023.tar`, repository file ID 296411. It contains 161 polygons in EPSG:26914. The browser layer removes height ordinates, simplifies polygons by 3 m in the native coordinate system with topology preservation, transforms to WGS84, and rounds coordinates to six decimals. Two source polygons contained self intersecting rings; a standard make_valid operation repairs their geometry before simplification. No new geologic contacts were interpreted. A source unit string `Kgrl\` is displayed as `Kgrl`; a null unit is labeled unclassified. These are surface bedrock units, not determinations of well completion intervals.

Colors are chosen for legibility and resemble the source legend. The layer is local GeoJSON, so no remote geology service is required. It does not extrapolate outside the original map footprint.

## Registration used for the divide

The previous map registered the supplied thesis Figure 2B to five published Hunt (2023) Table 2 wells: Farm Well 5747607, Johanson1 5747313, Johanson2 5747314, Buddy RV 5747316 and Hegemier5747602. The affine fit gives control residuals of 0.9–21.8 m. This registration is retained **only for the divide trace**, not for the current sampling points. Residuals measure control fit and do not establish sampling-coordinate accuracy.

## Groundwater divide

The approximate divide line is manually traced from thesis Figure 2A, which explicitly attributes its divide and geology to Hunt (2023b). The line was registered to panel B using common well symbols and transformed with the panel B affine fit. The dashboard therefore shows a **digitized approximation**, not the original GIS divide. A 300 m display tolerance is used for communication; it is neither a measured uncertainty nor a hydrologic model result. The source report calls the divide approximate. Its position may change with water levels and pumping.

The trace has not been recomputed from concentrations and should not be read as a current hydraulic boundary. Hunt report Figure53 independently corroborates the presence and broad path of the Middle Trinity groundwater divide, but is not substituted for the thesis line.

## Reproduction

The historical `geo_build.py` records the divide controls, source line vertices, transformations and the original geology preparation. Running it regenerates the historical coordinate layer. Run `scripts/import_master_database.py` afterward to restore authoritative master-workbook sampling coordinates. The importer preserves the divide and local geology layer. Original thesis and source chemistry files remain in place and are read only.
