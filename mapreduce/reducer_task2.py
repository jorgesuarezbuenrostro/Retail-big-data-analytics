#!/usr/bin/env python3
# reducer_task2.py
# Sums total quantity sold per country

import sys

current_country = None
total_quantity = 0.0

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue

    try:
        country, quantity = line.split('\t')
        quantity = float(quantity)
    except ValueError:
        continue

    if current_country == country:
        total_quantity += quantity
    else:
        if current_country:
            print(f"{current_country}\t{total_quantity:.2f}")
        current_country = country
        total_quantity = quantity

if current_country:
    print(f"{current_country}\t{total_quantity:.2f}")
