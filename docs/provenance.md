# Academic provenance and portfolio preparation

## Original contribution

Jorge Suárez confirmed that both the Databricks grocery exercise and the Online Retail Hadoop/Spark exercise were completed individually from instructor-provided guidance. Although the activity brief proposed group work, he completed the supplied work individually. The materials belong to DAMO 630, Advanced Data Analytics, in the Master of Data Analytics at the University of Niagara Falls, Canada. The guide defines an educational workflow involving Hadoop Streaming, Spark country-level summaries and FP-Growth.

The supplied implementation and executed notebooks demonstrate application of that workflow. No claim is made to have invented the mining algorithms or independently authored every instructional comment. The course guide is credited here; its full document and institutional sharing link are not redistributed.

## Two distinct cases

1. **Online Retail:** eight mapper/reducer scripts, the course CSV and `spark_code.ipynb`. The original Spark submission is retained in `notebooks/00_original_retail_spark.ipynb`, with an added provenance cell.
2. **Grocery affinity:** `module_3_affinity_analysis(1).ipynb`, exported from Databricks. Its original table is not included. The saved notebook is retained after removing the institutional sharing URL, two member-level HTML previews and Databricks-specific notebook metadata. Its historical error output remains visible.

Original file sizes and SHA-256 hashes are listed in `source_manifest.json`.

## Portfolio changes

- Added an executable local Spark notebook with portable file paths and one session lifecycle. It keeps the original retail FP-Growth thresholds and invoice-basket definition.
- Named the difference between net recorded value and positive-line sales value. Relabeled row counts as invoice lines.
- Added readable product descriptions to the rule table, CSV result exports, source tracking and charts.
- Stored the compressed retail data in verified parts with automatic reconstruction; the reconstructed bytes match the supplied archive exactly.
- Corrected unconditional first-row skipping in the first three mappers: only an actual CSV header is skipped, so a headerless input split retains its first record.
- Increased task 3's emitted line-value precision to six decimal places, avoiding the original rounding of every invoice line to two decimals before aggregation. Final country values are still displayed to two decimals.
- Added an independent pandas check of retail country summaries and the support/confidence/lift of the displayed retail rules.
- Extracted the grocery aggregate tables and recomputed their rule arithmetic. Added a chart of positive grocery affinities.
- Added local checks of the actual Streaming scripts, including headerless input and the chained global top-10 result.

These preparation changes used AI assistance for code cleanup, execution, validation, charts and documentation. They are portfolio extensions, not a claim that every addition was present in the original course submission.

## Validation boundaries

The retail portfolio notebook was executed end to end against the bundled CSV using Spark 4.0.0, producing 220 frequent itemsets and 63 rules. The tested environment is recorded in tested_environment.json. It can be rerun against the bundled CSV. The Streaming scripts are exercised locally; no new Hadoop/HDFS cluster execution is claimed. The grocery notebook contains a cached `NameError` for an undefined intermediate variable and a later saved rule table. The exported grocery metrics are internally consistent, but the historical execution order and raw data cannot be independently rebuilt from the supplied export.
