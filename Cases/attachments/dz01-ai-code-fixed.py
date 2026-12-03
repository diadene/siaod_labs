#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# -*- coding: utf-8 -*-
# Запуск оригинала:      python dz01-verification-starter.py --variant 4
# Запуск исправленного:  python dz01-verification-starter.py --variant 4 --code dz01-ai-code-fixed.py
"""Fixed sorting utilities..."""
from __future__ import annotations


def quicksort(data: list[int]) -> list[int]:
    if len(data) <= 1:
        return list(data)
    pivot = data[len(data) // 2]
    smaller = [x for x in data if x < pivot]
    equal = [x for x in data if x == pivot]
    larger = [x for x in data if x > pivot]
    return quicksort(smaller) + equal + quicksort(larger)


if __name__ == "__main__":
    example = [5, 2, 9, 1, 7]
    print("Input :", example)
    print("Sorted:", quicksort(example))