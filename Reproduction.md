# Reproducing the manuscript, version 2.2.0

Use the v2.2.0 tag. All current analysis programs and result files live in strict/. The earlier [v1 guide](Reproduction-v1.md) is historical. Use a fresh local copy for rebuilding, because scripts overwrite derived files. Never open benchmark or feed URLs or load model/cache files supplied by others.

## Choose a reproducible path

| Goal | Inputs beyond the checkout | Expected result |
|---|---|---|
| Check the archived numbers | Pinned Python environment | Two PASS messages. No training or live requests |
| Rebuild the seven forests | Exact P and U files | 10 group assignments, 70 model files, 140 source-specific test rows |
| Refit the additional controls | Same two files and locally generated caches | 170 validation rows in total |
| Rescore external samples | Local fits and the documented frozen inputs | Separate article, directory, origin and feed results |

### Set up once

Run these commands from a directory where you can write files. The reference environment was Windows x64 with Python 3.10.9. Save this guide before switching revisions if reading a newer branch.

~~~sh
git clone --branch v2.2.0 --depth 1 https://github.com/Abhi9942/phishing-url-format-audit.git
cd phishing-url-format-audit
git rev-parse HEAD
python --version
python -m venv .venv
~~~

Expect commit 8311dfb6fdb2f6635dc012b373f6f086594df02d. In PowerShell activate with `.\.venv\Scripts\Activate.ps1`. On POSIX use `. .venv/bin/activate`. If activation is unavailable, substitute the virtual environment's Python executable in every command. Keep Python assertions enabled. After entering strict/ the Windows interpreter is `..\.venv\Scripts\python.exe`.

## 1. Audit the deposited results offline

With Python 3.10.9 and the pinned dependencies, from the repository root:

    cd strict
    python -m pip install -r requirements.txt
    python -m pip check
    python check_release.py
    python validate_extension.py

The first check also rewrites macro_f1.csv. No raw data or network access is required after installation. Use python figures.py to regenerate the three main figures. Run from strict/ throughout. Figure 3 and Tables S2 and S3 retain the original samples.

Expect the first check to report 70 fits, 140 test results, 10 split manifests, 630 edit rows and 338 original article records. The second checks 170 operating points, 40 matched panels, 240 suffix counts, 490 external rows and 70 paired external results. If a check fails, confirm the commit, Python version, working directory, dependencies and unmodified CSVs before refitting.

### Trace a result

In thresholds.csv select seed 0 and config P. The stored threshold is 0.7206156090448704. The validation false-positive rate is 215 / 21,667 = 0.9923%. The same seed and configuration with test P in scores.csv has 248 / 26,751 = 0.9271%. The two rates have different denominators. For mixed fits the 1% constraint applies to pooled validation negatives. Each augmented fit selects its own threshold on the original validation rows. Use every ROC point in descending threshold order and retain the highest threshold maximizing recall under the cap. Score ties count as positive. Use full precision for decisions.

For a paired comparison, subtract M from MA within the same seed and test source before averaging. On U, the mean change in recall is −10.75 percentage points and the mean change in FPR is −2.39 points. Multiply fractional changes by 100 only once. PA and MA denote P+A and M+A. PH and PD denote P-H and P-D. P_stripped is a seed-0 projection. Exclude its two rows when counting the 140 tests. The 149 additional query articles and 2,173 additional positive records appear under new and earlier in expanded.csv. The all row there covers 238 query URLs only.

## 2. Refit from licensed inputs

See [sources and layout](strict/README.md). Check SHA256 digests against strict/INPUTS.sha256, resolving paths relative to the repository root. Provide PhiUSIIL_Phishing_URL_Dataset.csv and urlset.csv at the root. Place no raw data in a public commit. Use the bundled suffix list and pinned versions. Allow about 10 GB for local fits.

Check both benchmark files from strict/ before fitting. Run this one-line command in PowerShell or a POSIX shell.

~~~sh
python -c "from pathlib import Path as P; import hashlib; rows=[r.split() for r in P('INPUTS.sha256').read_text().splitlines()[:2]]; assert len(rows)==2 and all(hashlib.sha256((P('..')/f).read_bytes()).hexdigest()==h for h,f in rows); print('PASS - both benchmark files match')"
~~~

Record any mismatch as a changed input. Prepare a clean working copy for a refit. Allow about 10 GB for models in addition to source data and caches. The retained P-then-U row order must have 235,370 and 95,898 rows respectively, in 209,862 merged groups. Regenerating split arrays against reordered inputs invalidates row-level comparisons.

### Core models and checks

    python pre.py .
    python experiment.py
    python integrity.py
    python edits.py
    python factorial.py
    python bootstrap.py
    python summarize.py
    python check_release.py
    python figures.py

The core commands leave external.csv and article_flags.csv at their archived values. Figure 3 uses these saved results until external.py is run. For a local article-only check, run python recheck_articles.py after fitting.

### Additional controls

    python ten.py .
    python scheme.py .
    python diagnostic.py . > feature_counts.txt
    python paired_panel.py .
    python coverage.py .
    python extra_thresholds.py .
    python validate_extension.py --build

Use a UTF-8 shell. In Windows PowerShell 5.1 replace the diagnostic redirection with python diagnostic.py . | Out-File -Encoding utf8 feature_counts.txt to avoid UTF-16 output. The final command combines per-fit operating points, verifies the result against other saved outputs and rewrites validation_all.csv. Results can vary at ties with numerical libraries, summation order or different source snapshots. Do not silently combine changed populations with archived scores.

## 3. External records

For the original analysis, external.py additionally requires provider files, local directory snapshots and the publisher manifests described in [strict/README.md](strict/README.md). If those source snapshots are unavailable, use the frozen external.csv and article_flags.csv, and label any new data separately. The query outcomes are deposited. To reproduce the additional feed panel from the public snapshot revision identifiers, after the forest refits:

    python feed_replay.py
    python score_new.py .
    python unseen.py
    python validate_extension.py

Only feed_replay.py needs network access during this step. The [extension notes](Added-analyses.md) describe selection and scoring. The full rerun uses local positive.csv as offline text. Do not visit listed destinations.

For the original external panel run python external.py after providing every required input, then python check_release.py and python figures.py. A refreshed Crossref search or feed is a separate experiment. Keep collection dates, filtering rules and hashes alongside the new results. If a provider snapshot is missing, report that only the deposited analysis was checked. The archived counts cannot establish present-day page safety.

## Replaying the companion analysis

If you have the manuscript supplement with revision_stats.py, use the working copy included in that supplement or copy its strict/revision directory and both revision scripts into strict/ at the pinned commit. These files are separate from the historical tag. From strict/ run python revision_stats.py. This offline step reads stored domain counts and paired decisions. It writes operating_points.csv, paired_splits.csv, paired_tests.csv, external_summary.csv and external_splits.csv under revision/results/. The validation breakdown for the mixed models is in revision/validation_by_source.csv. Thresholds and rates in operating_points.csv use fractions. External percentages and differences in percentage points are labeled separately.

After fitting the seven core configurations and rebuilding the bootstrap tables, python revision_build.py followed by python revision_stats.py recomputes the companion inputs and summaries from your own models. The build requires matching benchmark bytes and saved model thresholds. It checks both domain keys and the original article decisions. Keep the archived files separate and report discrepancies instead of overwriting the reference results.

## 4. Evidence map for the v2.2.0 paper

| Manuscript | Files in strict/ |
| --- | --- |
| Tables 2â€“6 | markers.csv, source_partition.csv, overlap.csv, src/features.py, scores.csv |
| Table 7 and feature checks | edits.csv, feature_counts.txt, diagnostic.py |
| Table 8 | models.csv, scheme.csv, paired_panel.csv. Use model aug for M+A. Character controls with schemes appear as char in models.csv. |
| Table 9, S1 | scores.csv, main_summary.csv, pairs.csv, paired_stats.csv, bootstrap.csv |
| Tables 10â€“11, S2â€“S3 | article_flags.csv, external.csv, expanded.csv, unseen.csv, manifest.csv |
| Tables S4â€“S5 | validation_all.csv, thresholds.csv, additional_thresholds.csv, paired_panel.csv, scheme.csv |
| Tables S6â€“S7 | coverage.csv and paired_panel.csv |

Validation rates in validation_all.csv are percentages. Original scores.csv and thresholds.csv use fractions. A position in the split arrays refers to a retained URL in P-then-U order. Splits overlap, so SD describes dispersion, not independent replication. Thresholds are frozen after validation. Ties use score >= threshold.

The three additional suffixes are defined in paired_panel.py. They were selected after model development and before scoring them. Exact suffix counts in coverage.csv use the string following the authority including delimiters, before parsing. Zero occurrences do not imply unseen component tokens or equivalent feature vectors. Distinct-domain panels take the first record per domain block before sampling 2,000 without replacement (state 713). The denominator for recall is all PhiUSIIL phishing test records in each split. Each panel mean weights each split equally.
## Version 2.2.0 numerical note

The normalized forest uses parallel fitting with fixed state 42 followed by single-thread prediction for validation and testing. This fixes tree accumulation order close to the operating threshold. Relative to v2.1.0, the normalized M bare and slash percentages changed by 0.05 points in both seed 2 and seed 3. The normalized P seed 9 recall changed from 64.68% to 64.71%. The within-host equality after normalization is unchanged. The paired panel CSV retains full precision. Percentages in the paper are rounded after averaging. For limited-precision legacy inputs use the reported scale in each file. Thresholded decisions on exact floating point ties can vary across platforms.

The original unseen.py read the earlier publisher manifest instead of query_verification.csv when checking the added article cohort. Version 2.2.0 fixes the input path. Replaying the comparison regenerated the same 70 rows in unseen.csv. The external panel is exploratory and source-confounded. The number of unique URLs is unchanged across the ten fits.
