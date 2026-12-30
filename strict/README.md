# Reproduce the strict evaluation

## Files and layout

Start at the [current reproduction guide](../Reproduction.md). The following steps document the original seven forests. Run commands in strict/. Original data must be obtained separately. Check INPUTS.sha256 from the root. Pin Python 3.10.9 and the versions in requirements.txt. Native execution was on Windows x64. Parallel tree summation can change floating point ties.

1. Put PhiUSIIL_Phishing_URL_Dataset.csv from [UCI](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset) and urlset.csv from the [PhishStorm collection](https://doi.org/10.24342/f49465b2-c68a-4182-9171-075f0ed797d5) in the root. The URLset schema matches the catalogue. The local digest identifies the exact copy used. Do not visit benchmark URLs.
2. The external step additionally uses root files phishtank.csv (historical verified export), tranco.csv (rank, domain without header), and open.txt (OpenPhish Community Feed, 30 December 2026, commit 755ca2827e045977e4aff62172c7bd9666ebb8c8, 300 records). Use the providers’ authorized archives and terms. No feed content is redistributed. The source snapshots for the four curated Markdown directories go under code/ with URLs in the strict/INPUTS.sha256 file. If a matching archived snapshot is unavailable, use the deposited external.csv and report any refreshed experiment separately.
3. Publisher verification outcomes are frozen in verification.csv and the three code/ publisher CSVs. The later extension uses Crossref journal records dated 2025-01-01 through 2026-12-01 in descending publication order, five pages of 1,000 records on 30 December 2026. The first three eligible HTTPS articles per new site were retained. Optional crossref.py, select_records.py and verify.py rebuild a new sample in that order. Live indexes change. Run only in a fresh copy, review the destinations in candidates.csv, and follow publisher terms. Only approved publisher article metadata should be requested. These steps are unnecessary for offline model evaluation.

## Full run

Use an isolated working copy. Fitting and analyses overwrite the derived records. Allow space for about 10 GB of local models. Never load joblib files from third parties.

~~~sh
python experiment.py
python integrity.py
python edits.py
python factorial.py
python bootstrap.py
python external.py
python check_release.py
python summarize.py
python figures.py
~~~

The split arrays are in retained P-then-U row order. Labels 0, 1 and 2 mean train, validation and test. The label for a phishing URL is 1. Exact duplicates within each source are removed before grouping. The global block takes the transitive closure of ordinary and normalized registrable-domain aliases using the bundled offline suffix list. For unrecognized suffixes the full host is used. Empty host groups are removed. integrity.py checks each saved partition against both domain keys, the block and raw strings. overlap.csv and source_partition.csv store counts. Run with assertions enabled.

P and U refer to single-source forests. M pools the sources. PH fits origin-only P features. PD drops the four explicit path and query features. PA and MA augment training only. P_stripped is an input projection of the primary P fit, not another fit. scores.csv contains validation and both test sources. AP is the pr field. Unit rates are fractions and threshold is thr. pairs.csv contains within-seed changes. bootstrap.csv gives conditional percentile intervals from 2,000 paired domain resamples. The range of split means does not define a population confidence interval.

edits.csv uses all legitimate P origins for none and slash. The other seven variants share a random 2,000-row sample per split. factorial.csv uses a separate set of 2,000 distinct seed-0 domains and tests slash presence with twelve query conditions including no query. The interaction subtracts the no-query slash difference. These exploratory sensitivity checks do not imply synthetic pages exist.

external.csv reports per-seed URL and equal-domain means, by source, structure and sample. Nonempty queries take precedence. Article identity requires the expected DOI in metadata and a nonempty title on an HTTPS publisher page. The column verification denotes the Crossref extension. For the other three publisher cohorts see code/verify_publishers.py. The DOI checks involved live pages, while phishing URL scoring remained offline. Article labels refer to publication identity at retrieval. Directory and Tranco labels are proxies. OpenPhish and PhishTank supply positive-only recall. Do not use these samples to estimate real-world precision.
After experiment.py, python recheck_articles.py recomputes every publisher decision from article_flags.csv without requiring any feeds or directory files.
