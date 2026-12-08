#!/usr/bin/env python3
# mapper_task1.py
# Counts total transactions per country

import sys
import csv

def main():
    reader = csv.reader(sys.stdin)

    for row in reader:
        if row and row[0].lstrip("\ufeff").strip().lower() == "invoiceno":
            continue
        # Each row: [InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID, Country]
        try:
            country = row[7].strip()
            if country:
                print(f"{country}\t1")
        except IndexError:
            continue

if __name__ == "__main__":
    main()
