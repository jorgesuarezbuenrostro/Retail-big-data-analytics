# Data and attribution

## Online Retail

`online_retail.csv.gz` is a losslessly compressed copy of the CSV supplied with the course work. The repository stores the compressed bytes in `retail_parts/`, with a SHA-256 manifest in `retail_parts_manifest.json`. The Python scripts reconstruct and verify the archive automatically before reading it. Run `python scripts/data_files.py` from the project root to reconstruct it explicitly. It contains 541,909 invoice lines, 25,900 invoice identifiers and 38 country values. Its eight columns, record count, date window and sample records match the UCI Online Retail dataset.

**Citation:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33.

**Source:** https://archive.ics.uci.edu/dataset/352/online%2Bretail

**Dataset license:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/ . The dataset's attribution and license apply to the data, not automatically to the instructor's course code.

The UCI distribution is an Excel workbook. The supplied course copy is CSV; this repository adds gzip compression without changing its uncompressed bytes. The source CSV hash is recorded in `docs/source_manifest.json`. The supplied CSV has not been compared cell by cell against a new download of the UCI workbook.

| Column | Meaning |
| --- | --- |
| InvoiceNo | Invoice identifier; values starting with C indicate cancellations |
| StockCode | Product identifier, preserved as a string |
| Description | Product description |
| Quantity | Line quantity, including negative quantities |
| InvoiceDate | Invoice timestamp |
| UnitPrice | Unit price in pounds sterling |
| CustomerID | Customer identifier in the public dataset; unused for the basket definition |
| Country | Country associated with the customer |

## Grocery case

The Databricks notebook used a course-provided table with `Member_number`, `Date` and `itemDescription`. The original raw table and its public provenance are not available in the supplied files. This repository includes aggregate outputs only. The original institutional sharing URL and member-level preview tables have been removed from the saved notebook.

The name of the original table contains `5_m`; that name is not evidence of a verified five-million-row input. The saved output reports 391,447 member/day baskets.
