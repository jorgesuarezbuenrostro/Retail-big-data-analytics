#!/usr/bin/env python3
# mapper_task2.py
# Emits total quantity sold per country

import sys
import csv

def main():
    reader = csv.reader(sys.stdin)

    for row in reader:
        if row and row[0].lstrip("\ufeff").strip().lower() == "invoiceno":
            continue
        try:
            country = row[7].strip()
            quantity = float(row[3])
            if country and quantity > 0:
                print(f"{country}\t{quantity}")
        except (IndexError, ValueError):
            continue

if __name__ == "__main__":
    main()
