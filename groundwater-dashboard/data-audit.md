# Master database publication audit

Imported 2026-12-17 from `Geochemistry_Master_Database.xlsx`.

Source SHA-256: `cccc55dfdd3f1e52950ffb707600018fa9eed499ee071de3314e1bf4bf3fcc93`.

Source: Geochemistry_Master_Database.xlsx, supplied by Daniella Rempe; main sheet only. The workbook is read without modification. Its reported values are used directly; no additional blank correction, dilution selection or replicate averaging is applied.

Publication cohort: a reported charge-balance error within ±10%, complete major-ion inputs (Y:AG), and independently recalculated error within ±10%. Four rounded boundary records and records with missing/removed ion inputs are held back. This is a reproducible charge-balance screen, not a newly assigned author-approval flag.

Recalculated error = 100 × (sum cations − sum anions) / (sum cations + sum anions), using supplied meq/L columns. Explicit <LOD ion entries contribute zero to this balance check only; missing or removed ions do not pass verification.

Blanks and replicate sheets are QC context, not additional environmental samples. Removed values are excluded. <LOD and >LOD stay as qualified text and never enter numeric statistics or map color summaries. The source gives no numeric detection limit for these entries.

Source ppm and ppb for aqueous concentrations are displayed as mg/L and µg/L respectively. Nitrate is reported as NO3, not as nitrogen. Bacteria, isotopes and field measurements retain their own units. No drinking-water compliance rating is inferred.

All published measurements belong to the screened site/date cohort. Charge balance checks the ion chemistry; it does not independently certify the accuracy of bacteria, isotopes or every trace element. Values and removals rely on the supplied processed master table.

Collection dates and analyte-specific analysis dates are kept separate. Main-table values are not merged with the previous raw-data reconstruction. Source cells are recorded in the measurement table and CSV.

Map coordinates come from the main table. EC CS longitude is +98.1404638 in the source and corrected to −98.1404638 for map display; the original sign is preserved in the export. Sites without source coordinates remain available through the site menu. The workbook itself is not published.

## Counts

- sourceSamples: 538
- reported charge balance outside ±10%: 36
- acceptedSamples: 376
- numericValues: 11830
- qualifiedValues: 4822
- removedValues: 653
- unrounded charge balance outside ±10%: 4
- missing reported charge balance: 115
- incomplete ion inputs for charge-balance verification: 7
- sites: 40
- mappedSites: 34
- analytes: 50
- results: 16652
- collectionDates: 45
