#!/usr/bin/env python3
# reducer_task1.py
# Sums total transactions per country

import sys

current_country = None
count = 0

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue

    try:
        country, value = line.split('\t')
        value = int(value)
    except ValueError:
        continue

    if current_country == country:
        count += value
    else:
        if current_country:
            print(f"{current_country}\t{count}")
        current_country = country
        count = value

if current_country:
    print(f"{current_country}\t{count}")
