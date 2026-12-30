# Formatting shortcuts in domain-grouped phishing URL detection

Replication materials for an offline study of how lexical URL classifiers respond to a change in representation. A domain-grouped holdout alone did not expose the root-slash failure. The primary model flagged 297 of 26,923 legitimate test origins and all 26,923 after one slash was appended.

## Check the reported numbers

From the repository root use Python 3.10.9 and a clean virtual environment. No network access or model files are required for these checks after installing the dependencies.

~~~sh
python -m pip install -r requirements-replay.txt
cd code
python summarize.py
python audit.py
~~~

- [Historical five-split results](code/results/e2_results.csv) and [replayed results](code/replay.csv) are paired by seed, training configuration and test source. [Absolute differences](code/reconciliation.csv) allow inspection of numerical discrepancies. [Thresholds](code/replay_validation.csv) include validation denominators.
- [Ten P-only paired ablations](code/ablation.csv) use the same P test groups within each pair. The primary Domain split has seed -1 in the output.
- [Publisher article checks](code/article_rates.csv) and [individual predictions](code/article_predictions.csv) use DOI-matched public journal pages. The PLOS, Nature and Frontiers CSV files preserve inclusion and rejection outcomes. A match verifies article identity on the collection date. It cannot guarantee future safety.
- [Directory results](code/source_kind.csv) use presumed labels. They remain separate from verified pages. The directory records use hashed identifiers.
- [Extractor](code/src/features.py) and [experiment helpers](code/common.py) provide the precise input definitions and threshold selection rule.

## Refit the models

Place the unpacked PhiUSIIL and URLset CSVs in the repository root. Match the filenames and digests in SHA256.txt. Sources are [UCI PhiUSIIL](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset) and the [Aalto PhishStorm catalogue](https://doi.org/10.24342/f49465b2-c68a-4182-9171-075f0ed797d5). Confirm the hashes before comparing. The URLset file matches the published schema. The publisher download could not be independently byte-matched. Raw benchmark strings and trained models are excluded. Never visit benchmark URLs.

With requirements-replay.txt installed, run from code/ in a separate working copy. Allow several GB for intermediate model files. These commands overwrite generated results.

~~~sh
python check.py
python ablate.py
python replay.py
python articles.py
python audit.py
~~~

Run articles.py only on models created locally by the preceding commands. Do not load untrusted joblib files. The public publisher CSVs are frozen. Optional verify_publishers.py collects a new snapshot from the specified journal indexes and overwrites those CSVs. Use a fresh directory and respect publisher access policies. The live indexes change daily.

### Partition definitions

All indices are zero-based after the exact deduplication and parsing in common.py. phi_N.csv.gz and url_N.csv.gz give train, validation, test and excluded assignments for seeds 0 through 4. Excluded rows lie in a reserved domain in the other source. Ponly_N.npy encodes training as 0, validation as 1 and test as 2. The 10 standalone pairs omit the other-source exclusion. The primary split uses the provided Domain column and seeds 42 and 17. In grouped runs the bundled suffix snapshot is used with network suffix updates disabled. A replay is evidence of consistent aggregate results, not proof of identity to an unavailable historical row manifest.

### Sensitivity analysis

The alternative suffix snapshot and directory experiment use a separate environment with requirements.txt and tldextract 5.1.3. See [instructions](Reproduction.md). Do not merge those rows with the 5.4.0 series. Equal seed numbers need not identify the same groups. Historical single-source controls are reported in code/results and are not additional fresh fits.

### Interpretation

Rates in CSV files are fractions. Positive class means phishing. AP is average precision. Report split means and sample standard deviations, not pooled counts. Augmentation affects training and validation together. Shared domains within a publisher make article observations dependent. Do not interpret these samples as estimates of security for arbitrary traffic.
 
## Figures and release

Install matplotlib 3.10.7 and run python figures.py in code/ to reproduce the paired transfer plot and the within-link intervention plot. Release v1.0.0 preserves the analysis tables, including the 136 individually verified article links and 50 archived comparisons. No raw benchmark files or fitted models are distributed.
