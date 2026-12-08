# Measurement and methodology

## Retail country summaries

Each CSV record is an invoice line. `InvoiceNo` defines the basket; it is not interchangeable with a line count. The retail data contains 541,909 lines and 25,900 distinct invoice identifiers.

The original Spark country calculation removes null Country, Quantity and UnitPrice values and aggregates Quantity × UnitPrice, including negatives. The portfolio edition also rejects blank country names. The original mapper for task 2 keeps positive quantities; task 3 keeps positive quantities and positive prices. Those filters are preserved and checked separately rather than treated as equivalent revenue definitions.

Currency is GBP. Net recorded value includes cancellations, returns and adjustments as represented by the input. Positive-line sales value excludes negative/zero quantities and prices. Neither measure establishes recognized financial revenue, margin, cash receipts or profitability.

## Retail FP-Growth

The Spark implementation uses `pyspark.ml.fpm.FPGrowth`. It groups distinct StockCode values by InvoiceNo, with minimum support 0.02 and minimum confidence 0.30. That reproduces the original exercise's basket definition, including cancellation invoice identifiers and any non-merchandise codes present in the source. Repeated product lines within an invoice become one presence indicator; quantity does not weight itemset frequency.

For itemsets A and B:

- Support(A ∪ B) = baskets containing every item in A ∪ B / all baskets.
- Confidence(A → B) = support(A ∪ B) / support(A).
- Lift(A → B) = confidence(A → B) / support(B).

Lift compares the observed joint frequency with the product of marginal frequencies. It is not a causal effect, statistical significance test or out-of-sample accuracy score. A high value can reflect matching variants, structural bundles or rare consequents. The displayed top rules are descriptive results on the same dataset used to mine them.

Before a promotion or recommendation experiment, define eligible positive purchases, exclude cancellations and non-merchandise codes, examine threshold sensitivity, check product availability and margin, and evaluate on later data. Those steps are proposed follow-up work, not completed commercial validation.

## Grocery pairwise affinity

The original Databricks code groups by member and date and applies `collect_set` to item descriptions. Multiple visits by the same member on one day can be merged; distinct quantities are discarded. It counts singletons and unordered pairs, then forms both rule directions. This is pairwise, Apriori-style counting through k=2, rather than Spark's FP-Growth implementation.

The saved thresholds are 1% support and 10% confidence. The arithmetic review checks all nine exported pairs and all 13 displayed rules against their singleton counts and the recorded denominator of 391,447 baskets. The full raw dataset and all 62 reported frequent singleton rows are unavailable; only the top 30 singleton rows are exported. This review cannot independently re-establish the original basket count or raw-data quality.

## Distributed-processing scope

The Streaming scripts express map, shuffle and reduce operations. The local harness runs those scripts with the operating system's sort and checks results against pandas. The new Spark run uses local execution. No fresh Hadoop cluster run, Spark-versus-Hadoop speed comparison, distributed scaling benchmark or production deployment is claimed. The original Spark notebook's five partitions are an observation from that historical environment, not a stable property of the dataset. The included gzip input is not splittable into independent compressed-file partitions.

## References

- [Apache Spark 4.0.0 frequent pattern mining](https://spark.apache.org/docs/4.0.0/ml-frequent-pattern-mining.html)
- [Apache Hadoop Streaming](https://hadoop.apache.org/docs/current/hadoop-streaming/HadoopStreaming.html)
- [Databricks notebook import/export](https://docs.databricks.com/aws/en/notebooks/notebook-export-import)
- [UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online%2Bretail)
