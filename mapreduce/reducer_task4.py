#!/usr/bin/env python3
# reducer_sort.py
# Sorts countries by total revenue (descending) and shows top N

import sys

data = []

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue

    try:
        revenue, country = line.split('\t')
        data.append((float(revenue), country))
    except ValueError:
        continue

# Sort by revenue descending and print top 10
for revenue, country in sorted(data, reverse=True)[:10]:
    print(f"{country}\t{revenue:.2f}")
