# Reproducing the manuscript, version 2.2.0

Use the v2.2.0 tag. All current analysis programs and result files live in strict/. The earlier [v1 guide](Reproduction-v1.md) is historical. Use a fresh local copy for rebuilding, because scripts overwrite derived files. Never open benchmark or feed URLs or load model/cache files supplied by others.

## 1. Audit the deposited results offline

With Python 3.10.9 and the pinned dependencies, from the repository root:

    cd strict
    python -m pip install -r requirements.txt
    python check_release.py
    python validate_extension.py

The first check also rewrites macro_f1.csv. No raw data or network access is required after installation. Use python figures.py to regenerate the three main figures. Run from strict/ throughout. Figure 3 and Tables S2 and S3 retain the original samples.

## 2. Refit from licensed inputs

See [sources and layout](strict/README.md). Check SHA256 digests against strict/INPUTS.sha256, resolving paths relative to the repository root. Provide PhiUSIIL_Phishing_URL_Dataset.csv and urlset.csv at the root. Place no raw data in a public commit. Use the bundled suffix list and pinned versions. Allow about 10 GB for local fits.

    python pre.py .
    python experiment.py
    python integrity.py
    python edits.py
    python factorial.py
    python bootstrap.py
    python summarize.py
    python ten.py .
    python scheme.py .
    python diagnostic.py . > feature_counts.txt
    python paired_panel.py .
    python coverage.py .
    python extra_thresholds.py .
    python validate_extension.py --build

Use a UTF-8 shell. The final command combines per-fit operating points, verifies the result against other saved outputs and rewrites validation_all.csv. Results can vary at ties with numerical libraries, summation order or different source snapshots. Do not silently combine changed populations with archived scores.

## 3. External records

For the original analysis, external.py additionally requires provider files, local directory snapshots and the publisher manifests described in [strict/README.md](strict/README.md). If those source snapshots are unavailable, use the frozen external.csv and article_flags.csv, and label any new data separately. The query outcomes are deposited. To reproduce the additional feed panel from the public snapshot revision identifiers, after the forest refits:

    python feed_replay.py
    python score_new.py .
    python unseen.py
    python validate_extension.py

Only feed_replay.py needs network access during this step. The [extension notes](Added-analyses.md) describe selection and scoring. The full rerun uses local positive.csv as offline text. Do not visit listed destinations.

## 4. Evidence map

| Manuscript | Files in strict/ |
| --- | --- |
| Tables 2–6 | markers.csv, source_partition.csv, overlap.csv, src/features.py, scores.csv |
| Table 7 and feature checks | edits.csv, feature_counts.txt, diagnostic.py |
| Table 8 | models.csv, scheme.csv, paired_panel.csv. Use model aug for M+A. Character controls with schemes appear as char in models.csv. |
| Table 9, S1 | scores.csv, main_summary.csv, pairs.csv, paired_stats.csv, bootstrap.csv |
| Tables 10–11, S2–S3 | article_flags.csv, external.csv, expanded.csv, unseen.csv, manifest.csv |
| Tables S4–S5 | validation_all.csv, thresholds.csv, additional_thresholds.csv, paired_panel.csv, scheme.csv |
| Tables S6–S7 | coverage.csv and paired_panel.csv |

Validation rates in validation_all.csv are percentages. Original scores.csv and thresholds.csv use fractions. A position in the split arrays refers to a retained URL in P-then-U order. Splits overlap, so SD describes dispersion, not independent replication. Thresholds are frozen after validation. Ties use score >= threshold.

The three additional suffixes are defined in paired_panel.py. They were selected after model development and before scoring them. Exact suffix counts in coverage.csv use the string following the authority including delimiters, before parsing. Zero occurrences do not imply unseen component tokens or equivalent feature vectors. Distinct-domain panels take the first record per domain block before sampling 2,000 without replacement (state 713). The denominator for recall is all PhiUSIIL phishing test records in each split. Each panel mean weights each split equally.
## Version 2.2.0 numerical note

The normalized forest uses parallel fitting with fixed state 42 followed by single-thread prediction for validation and testing. This fixes tree accumulation order close to the operating threshold. Relative to v2.1.0, the normalized M bare and slash percentages changed by 0.05 points in both seed 2 and seed 3. The normalized P seed 9 recall changed from 64.68% to 64.71%. The within-host equality after normalization is unchanged. The paired panel CSV retains full precision. Percentages in the paper are rounded after averaging. For limited-precision legacy inputs use the reported scale in each file. Thresholded decisions on exact floating point ties can vary across platforms.

The original unseen.py read the earlier publisher manifest instead of query_verification.csv when checking the added article cohort. Version 2.2.0 fixes the input path. Replaying the comparison regenerated the same 70 rows in unseen.csv. The external panel is exploratory and source-confounded. The number of unique URLs is unchanged across the ten fits.
