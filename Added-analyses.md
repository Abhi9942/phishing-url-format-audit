# Additional analyses for v2.2.0

Use the data preparation and environment in Reproduction.md. Run from strict/ with the source CSVs one directory above it. The commands below require Python 3.10, scikit-learn 1.7.2, pandas 2.3.3, NumPy 2.2.6, tldextract 5.4.0 and requests. Use an isolated working copy. Outputs overwrite local copies of the corresponding result files. Never load untrusted model or cache files.

    python pre.py .
    python experiment.py
    python ten.py .
    python scheme.py .
    python diagnostic.py . > feature_counts.txt
    python paired_panel.py .
    python coverage.py .
    python extra_thresholds.py .
    python validate_extension.py --build
    python feed_replay.py
    python score_new.py .
    python unseen.py

Run summarize.py after experiment.py if regenerating the core threshold CSV. The command for diagnostic.py assumes UTF-8 shell output. External scoring requires the deposited article_flags.csv. Run python validate_extension.py again after unseen.py.

The character-only rerun requires just scheme.py and the benchmark inputs plus the frozen split files and original feature modules. It can load the prepared local cache d or reconstruct the population. The sole change relative to the character rows of ten.py is removal of a leading scheme and its separator before hashing, at every stage. A new threshold is selected for each refit. The www prefix is retained. Table 8 uses arithmetic means over seeds within training source and model. models.csv contains the ten.py results, with panel counts divided by 20 to give percentages, and P recall rounded to two decimals per split. scheme.csv contains the additional 20 fits. Interaction in points equals both minus query minus slash plus bare. SD uses nine degrees of freedom.

feature_counts.txt columns are seed, model and six alert counts out of 2,000 for the query as observed, restoring question and equals counts, special count only, special ratio only, both special features and all four together. PD is P-D.

query_verification.csv and checked2.csv contain frozen Crossref outcomes for the two additional query panels. The original verification.csv is distinct. The first new panel used ten 1,000-record Crossref pages for journal articles dated 2024-01-01 through 2026-12-01, using DOI, resource and title. The targeted panel considered prefixes 10.14744, 10.22271, 10.52711, 10.56975, 10.5937 and 10.7256 in that order. The first three filled the quota. Use the archived outcomes for reproducibility. Page contents and index order may change.

manifest.csv gives OpenPhish commit identifiers and SHA256 digests. feed_replay.py retrieves only the archived text snapshots. Do not visit feed destinations. The generated positive.csv contains potentially malicious links and must stay local. expanded.csv contains rates by cohort. unseen.csv pairs the 149 new query pages and the 2,173 additional feed URLs for Table 10. Compute mean and sample SD by model. These cohorts are source-confounded. They do not measure browser traffic performance.
