# Historical v1 only. For the revised study use [strict/README.md](strict/README.md).
Reproduction guide | 30 December 2026

The tables can be checked without downloading URL data. From code/ run python summarize.py with pandas and NumPy. This verifies the 50 two-class test rows per series and the 25 fresh validation constraints. All CSV rates are fractions. Mean and sample SD are calculated across seeds. A blank field is unavailable or undefined. For single-class groups the CSV records the relevant rate only. The suffix value none denotes the empty string.

Table 3: src/features.py (ordered definitions, parsing, keyword and shortener lists).
Tables 4�5: primary.txt and check.py. Marker codes 0 neither, 1 slash, 2 question mark, 3 both.
Tables 6�7: results/e2_results.csv, archive_summary.csv, archive_deltas.csv and archive_paired_summary.csv. Use percentage points for recall and FPR. Historical controls are in results/e1_scheme_control.csv and results/e4_charngram.csv.
Table 8: matched.csv, source_kind.csv, kind.csv, source.csv and equal_domain.csv. ID and group are SHA-256 of URL and registrable domain. Flags are binary. 'registered' indicates a .gov registry match only. 'stripped' and 'root_normalized' refer to the primary forest.
Tables 9�10: repeat.csv, fresh_summary.csv, fresh_deltas.csv, thresholds.csv and edits.csv. Check the validation denominator for augmented runs. No historical validation rates are imputed.

Retraining from matching inputs
Use Windows x64 Python 3.10.9 and pip install -r requirements.txt from the package root. Obtain PhiUSIIL from UCI (dataset 967) and the PhishStorm-schema urlset.csv with domain,label columns. Place both unpacked CSVs at package root. Save the five public files in code/ using names and URLs in SHA256.txt. Compare hashes before rerunning. Live branches can change. The raw snapshots, URL strings and original datasets are not distributed. The public lists are convenience samples and contain no independent page-level verification.

Run these commands from code/ in a fresh copy. They overwrite computed outputs.
python check.py
python repeat.py --seeds 0 1 2 3 4 --out repeat.csv
python directory.py --seeds 0 --configs phiusiil combined phiusiil_aug combined_aug
python matched.py
python summarize.py

Use that configuration order to preserve random-number consumption. The primary classification check is TP 13695, FP 297, FN 6014, TN 26626. Different package versions, suffix snapshots or row order may alter grouped runs. The repeated source holdouts exclude the union of test groups. No external site is contacted by the scoring code. The raw directory snapshots and benchmark hashes are needed only for retraining.


