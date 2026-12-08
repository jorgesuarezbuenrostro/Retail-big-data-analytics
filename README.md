# Retail Big Data Analytics & Market Basket Analysis

**Hadoop MapReduce · PySpark · FP-Growth · Databricks · Commercial interpretation**

Which markets drive recorded sales, and which products are bought together often enough to justify further commercial testing?

This portfolio connects data-processing workflows with practical questions about market concentration, revenue measurement and cross-selling. It brings together an Online Retail exercise using Hadoop Streaming and Spark, and a separate grocery-affinity exercise completed in Databricks.

**541,909 retail invoice lines · 25,900 invoice IDs · 38 countries · 391,447 grocery baskets in saved course outputs**

## Explore the work

| Component | What it demonstrates | Evidence |
| --- | --- | --- |
| [Retail analytics and FP-Growth](notebooks/01_retail_spark_portfolio.ipynb) | Country aggregation, invoice baskets, frequent itemsets, support, confidence and lift | Executed portfolio notebook, supplied retail CSV and independently checked results |
| [Hadoop Streaming tasks](mapreduce/README.md) | Mappers, reducers, aggregation and a chained country-ranking job | Eight Python scripts and a local map–shuffle–reduce validation |
| [Grocery affinity analysis](notebooks/02_grocery_affinity_saved.ipynb) | Member/day basket construction and pairwise association rules in PySpark | Historical Databricks outputs and checked aggregate tables; original grocery data remains external |

## 1. Which markets drive recorded invoice value?

![Country concentration in Online Retail](assets/retail_market_concentration.png)

The United Kingdom accounts for approximately **84.0% of net recorded invoice value** in the supplied retail data. The Netherlands, EIRE and Germany lead the remaining countries by this measure.

The measurement definition matters. The original Spark exercise includes negative quantities and price adjustments. The revenue mapper keeps only positive quantities and positive unit prices. This edition names those views explicitly and checks each one against the corresponding filter.

- **Net recorded value:** quantity × unit price across valid invoice lines, including negative values.
- **Positive-line sales value:** quantity × unit price where both quantity and price are positive.

Neither measure is profit. A CSV row is an invoice line; an invoice can contain many lines.

## 2. Which products show meaningful co-purchase patterns?

![High-lift rules in the retail data](assets/retail_product_affinities.png)

A fresh local Spark 4.0.0 run at **2% minimum support** and **30% minimum confidence** produces **220 frequent itemsets and 63 association rules** under the original invoice-basket definition. Strong associations appear among matching product variants. For example, baskets containing the green and roses Regency teacups also contain the pink variant in approximately **70.0%** of cases, with **lift 22.61** and **support 2.12%**.

That is a candidate for further investigation. These are matching items that may already be merchandised together. The original definition also includes cancellation invoices. A commercial recommendation would first require a purchase-only analysis, review of non-merchandise codes, margins and stock availability, followed by a controlled test. No increase in revenue or conversion is claimed.

[Inspect the rule table with product descriptions](results/retail/spark_top_association_rules.csv).

## 3. A second case: grocery affinity in Databricks

The separate grocery exercise reports **391,447 member/day baskets**, 62 frequent single items, nine frequent pairs and 13 displayed association rules at 1% support and 10% confidence. Only the top 30 singleton counts were exported.

![Positive grocery affinities](assets/grocery_product_affinities.png)

Milk and organic vegetables appear together in **25,060 baskets**. The organic-vegetables → milk rule has **39.15% confidence** and **lift 2.00**. Eight of the 13 directional rules have lift above 1; five have lift below 1 despite meeting the confidence threshold. That distinction prevents popular products from being treated automatically as useful cross-selling opportunities.

The grocery figures come from saved Databricks outputs. Their arithmetic is checked from exported aggregate counts. They are separate from the retail dataset and do not represent a fresh run of the original grocery table.

## Reproduce or review

The compressed retail CSV is included with [dataset attribution](data/README.md) and reconstructed automatically from verified parts on first use. The grocery raw data is not included.

For the tables, charts and independent checks:

```bash
python -m pip install -r requirements.txt
python scripts/review_results.py
```

To rerun the retail Spark notebook, install a Java runtime compatible with Spark 4.0.0, then run:

```bash
python -m pip install -r requirements-spark.txt
python scripts/run_spark_notebook.py
```

For the actual Streaming scripts through a local shuffle on Linux, macOS or WSL:

```bash
python scripts/run_local_mapreduce.py
```

That local check does not start a Hadoop cluster or measure distributed performance. [Hadoop/HDFS execution instructions](mapreduce/README.md) describe the original architecture.

## Academic origin and contribution

**Jorge Suárez · Master of Data Analytics, University of Niagara Falls, Canada.**

Both exercises were completed individually by Jorge Suárez using instructor-provided guidance in DAMO 630, Advanced Data Analytics. The supplied materials include the mapper/reducer scripts, the retail CSV, an executed Spark notebook and the Databricks grocery notebook. This portfolio edition adds clearer definitions, portable execution, source tracking, independent checks and business-focused visualizations. [Provenance and changes](docs/provenance.md) distinguish the course work from the portfolio preparation.

[Methodology and limitations](docs/methodology.md) · [Validation results](results/validation_summary.json) · [LinkedIn](https://www.linkedin.com/in/jorgesuarez-data-analytics-scientist/)
