# Formatting Shortcuts in Phishing URL Detection Despite Domain-Grouped Evaluation

**[Reproduction guide](Reproduction.md)** · [Per-fit thresholds](strict/thresholds.csv) · [Test results](strict/scores.csv)

Start with the **Check the release** below. The archived release [v2.2.0](https://github.com/Abhi9942/phishing-url-format-audit/tree/v2.2.0) includes the seven forests from v2.0.0 and additional controls. Use the tag to pin the data and code, and this guide for the run order. All current experiments run from `strict/`. The tables contain 70 core fits and 100 additional operating points. A comparison between two models must match both seed and test source.

The [paired panel](strict/paired_panel.csv) compares mixed, root-normalized and augmented forests on identical domains. The [validation table](strict/validation_all.csv) contains thresholds, denominators and false-positive counts for 170 fits. [Coverage](strict/coverage.csv) gives exact suffix frequencies in each training partition. These are offline evaluations. The first release used different grouping rules across sources. Version 2 replaces the primary split, all model fits, the validation protocol, external results and figures. Files under code/ belong to [v1](https://github.com/Abhi9942/phishing-url-format-audit/tree/v1.0.0) except for the three publisher manifests reused as frozen input. Earlier performance figures are superseded.

## Additional analyses

See [reproduction instructions](Added-analyses.md) for raw and scheme-stripped character fits, canonicalization, additional learners, verified natural queries and the 29-snapshot feed. The original cohort and figures remain available for comparison.

## Main findings

- [Ten global splits](strict/overlap.csv) have zero shared domain groups between every pair of partitions. All seven configurations use the same underlying assignment in each split.
- Appending one slash changed 26,503 previously negative decisions on 26,751 legitimate primary test origins. On mixed training the size of this effect depends on the query. See the [matched query experiment](strict/factorial.csv).
- On PhishStorm, training-only augmentation of the mixed model lowered mean FPR from 3.30% to 0.91%, with recall falling from 74.82% to 64.07%. These estimates use the same unmodified validation rows.
- The initial [publisher audit](strict/article_flags.csv) contains 338 individually matched article links on 153 registrable domains. The [external results](strict/external.csv) separate verified articles, proxy labels, historical phishing records and a December 2026 OpenPhish snapshot.

![Slash effect conditional on query](strict/Fig1.png)

[Expanded panels](strict/expanded.csv) add 149 DOI-confirmed query pages (487 verified articles overall) and extend the feed to 2,258 distinct eligible URLs across 29 snapshots. The [two-class analysis](strict/unseen.csv) uses only the additions. Class and source remain confounded.

## Check the release

Use Python 3.10.9 in an activated virtual environment. From the repository root, run the following commands in a disposable checkout. Only package installation needs a network connection. The first check rewrites macro_f1.csv.

~~~sh
cd strict
python -m pip install -r requirements.txt
python check_release.py
python validate_extension.py
~~~

Expect PASS messages covering 70 fits, 140 core test results and 170 total operating points. These checks validate deposited counts, manifests and rate identities. Running python summarize.py or python figures.py from strict/ overwrites the corresponding summaries or figures. Recomputing domain membership itself requires the original inputs. See [the protocol and file map](strict/README.md). The primary manuscript uses seed 0 and reports ten-split means separately.

## Scope

These are offline lexical experiments. No browser interception or deployment guarantee is claimed. No executable models, user browsing histories or raw phishing links are included. Publisher verification records document article identity at collection time. They do not certify later page safety.
