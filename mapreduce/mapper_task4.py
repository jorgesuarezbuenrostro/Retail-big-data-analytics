#!/usr/bin/env python3
# mapper_sort.py
# Reads country and revenue, prepares data for sorting

import sys

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue

    try:
        country, revenue = line.split('\t')
        revenue = float(revenue)
        # Emit revenue first so Hadoop can sort by it numerically
        print(f"{revenue:.2f}\t{country}")
    except ValueError:
        continue
