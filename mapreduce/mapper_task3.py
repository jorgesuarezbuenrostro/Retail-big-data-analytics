#!/usr/bin/env python3
# mapper_task3.py
# Emits total revenue (quantity × unit price) per country

import sys
import csv

def main():
    reader = csv.reader(sys.stdin)

    for row in reader:
        if row and row[0].lstrip("\ufeff").strip().lower() == "invoiceno":
            continue
        try:
            quantity = float(row[3])
            unit_price = float(row[5])
            country = row[7].strip()

            if country and quantity > 0 and unit_price > 0:
                revenue = quantity * unit_price
                print(f"{country}\t{revenue:.6f}")
        except (IndexError, ValueError):
            continue

if __name__ == "__main__":
    main()
