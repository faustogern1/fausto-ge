# EU Regions explorer — source

Source for the interactive explorer served at https://fausto.ge/eu-regions/
("Digital Capabilities in the European Regions").

## Contents
- `build_explorer.R` — R script that generates the self-contained `explorer.html`
- `data/` — the six input files the script reads:
  `region_layer_matrix.rds`, `region_averages.rds`, `region_typology.rds`,
  `current_capabilities.rds`, `potential_capabilities.rds`, `eu27_nuts2_sf.rds`

## Rebuild
1. In `build_explorer.R`, point `an_dir` (line ~26) at this folder's `data/`
   (the committed copy still points at the original working directory on G:).
2. Run the script in R. It produces `explorer.html`.
3. Deploy: copy the output over the served page and push:
   ```
   cp explorer.html ../eu-regions/index.html
   git add . && git commit -m "Update EU regions explorer" && git push
   ```

## Downloadable data files
The page's "Download data" button (and the footer link, and the deep link
`#download`) opens a section of the About window that links to the final
indicators in `../eu-regions/data/`: five CSV files (plain UTF-8, no byte-order
mark, LF line endings), a zip of them, and the Excel workbook itself for Excel
users. They are written by `export_csv.py` (Python 3, standard library only)
from the Excel export of the analysis:
```
python3 export_csv.py "G:/My Drive/phd works/eurostack regions/analysis/out/260712 digital capabilities data.xlsx"
```
Current files: data of 2026-07-09, from the export of 2026-07-12 (checked on
2026-12-04: same values as the `.rds` files in `data/` and as the page).

The indicators are results of the DG Regio contract: under Article 13 of the
general conditions for low value contracts the European Union owns them and
holds the exclusive rights to make them available to the public, and
Article 13.10 requires the funding statement and disclaimer shown on the page.
When the analysis moves: export a new workbook with the same sheets (README,
Region averages, By layer, Current components, Potential components), rerun the
script, and update the data date written in the "Download the data" section of
`build_explorer.R`.

Snapshot taken 2026-07-12 from
`G:\My Drive\phd works\eurostack regions\automated versions\260507 analysis\`
(script of 2026-07-12; data of 2026-07-09). That folder remains the working
copy — re-copy script + data here when the analysis moves.
