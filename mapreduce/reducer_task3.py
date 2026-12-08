#!/usr/bin/env python3
# reducer_task3.py
# Sums total revenue per country

import sys

current_country = None
total_revenue = 0.0

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue

    try:
        country, revenue = line.split('\t')
        revenue = float(revenue)
    except ValueError:
        continue

    if current_country == country:
        total_revenue += revenue
    else:
        if current_country:
            print(f"{current_country}\t{total_revenue:.2f}")
        current_country = country
        total_revenue = revenue

if current_country:
    print(f"{current_country}\t{total_revenue:.2f}")
