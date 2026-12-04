#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР 6. Линейный, бинарный и интерполяционный поиск — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-06 и правилами использования генеративного ИИ
(docs/ai-verification.md).

Каждая функция поиска работает с отсортированным по неубыванию массивом
и возвращает пару (индекс найденного элемента или -1, число сравнений ключей).

Запуск: python lab06-search-starter.py --variant N
"""
from __future__ import annotations

import argparse
import bisect
import random
import statistics
import time
import matplotlib.pyplot as plt
# ---------------------------------------------------------------------------
# 1. Алгоритмы поиска (реализуются вручную, без in/index/bisect в основной части)
# ---------------------------------------------------------------------------


def linear_search(a: list[int], key: int) -> tuple[int, int]:
    """Линейный поиск первого вхождения key.

    Возвращает (индекс первого вхождения или -1, число сравнений ключей).
    Ожидаемая сложность: O(n).
    """
    # TODO: реализовать проход слева направо со счётчиком сравнений

    if len(a) <= 0:
        return (-1, 0)
    count = 0
    for i in range(len(a)):
        count += 1
        if a[i] == key:
            return (i, count)

    return (-1, count)


def binary_search(a: list[int], key: int) -> tuple[int, int]:
    """Бинарный поиск key в отсортированном массиве.

    Возвращает (индекс любого вхождения или -1, число сравнений ключей).
    Аккуратно поддерживайте инвариант обеих границ lo и hi: искомый элемент,
    если он есть, всегда лежит в текущем отрезке; цикл обязан завершаться.
    Ожидаемая сложность: O (log n).
    """
    # TODO: реализовать через инвариант границ lo <= hi (или lo < hi — но
    # TODO: тогда согласовать вычисление mid и сужение отрезка!)

    if (len(a) == 0 or a == []):
        return (-1, 0)

    if len(a) == 1:
        if a[0] == key:
            return (0, 1)
        else: return (-1, 1)
    left, right = 0, len(a) - 1
    count = 0
    while left <= right:
        middle = (left + right) // 2

        if a[middle] == key:
            count += 1
            return (middle, count)

        elif a[middle] < key:
            count += 1
            left = middle + 1

        elif a[middle] > key:
            count += 1
            right = middle - 1

        else: return (-1, count)
    return (-1, count)

def interpolation_search(a: list[int], key: int) -> tuple[int, int]:
    """Интерполяционный поиск key в отсортированном массиве.

    Возвращает (индекс любого вхождения или -1, число сравнений ключей).
    Позиция зонда: mid = lo + (key - a[lo]) * (hi - lo) // (a[hi] - a[lo]).
    Обязательно защититься от деления на ноль при a[hi] == a[lo] и от выхода
    key за пределы [a[lo], a[hi]]. Средняя сложность на равномерных данных: O( log log n).
    """

    if (len(a) == 0 or a == []):
        return (-1, 0)

    if len(a) == 1:
        if a[0] == key:
            return (0, 1)
        else: return (-1, 1)

    left = 0
    right = len(a) - 1
    count = 0
    while left <= right and a[left] <= key <= a[right]:
        count += 1
        if a[left] == a[right]:
            if a[left] == key:
                return (left, count)
            return (-1, count)

        mid = left + (key - a[left]) * (right - left) // (a[right] - a[left])
        count += 1
        if a[mid] == key:
            return (mid, count)
        elif a[mid] < key:
            left = mid + 1
        else:
            right = mid - 1

    if count == 0 and len(a) > 0:
        count = 1

    return (-1, count)

    # TODO: реализовать с зондом по формуле интерполяции и счётчиком сравнений

# ---------------------------------------------------------------------------
# 2. Данные по варианту: два распределения, присутствующие/отсутствующие ключи
# ---------------------------------------------------------------------------


def make_dataset(n: int, distribution: str, rng: random.Random) -> list[int]:
    """Отсортированный массив n ключей: 'uniform' — равномерное распределение,
    'exponential' — неравномерное (экспоненциальное, значения сгущаются у нуля)."""
    if distribution == "uniform":
        return sorted(rng.randint(0, 10 * n) for _ in range(n))
    if distribution == "exponential":
        return sorted(int(rng.expovariate(1.0 / 1000.0)) for _ in range(n))
    raise ValueError(f"неизвестное распределение: {distribution!r}")


def pick_keys(a: list[int], rng: random.Random, count: int,
              present: bool) -> list[int]:
    """count ключей для серии поисков: присутствующие берутся из массива,
    отсутствующие подбираются вне множества его значений."""
    if present:
        return [a[rng.randrange(len(a))] for _ in range(count)]
    have = set(a)
    hi = (a[-1] if a else 0) + 2
    keys: list[int] = []
    while len(keys) < count:
        k = rng.randint(-hi, hi)
        if k not in have:
            keys.append(k)
    return keys


# ---------------------------------------------------------------------------
# 3. Репрезентативные тесты и инварианты (шаги 1–3 методики верификации)
# ---------------------------------------------------------------------------

ALGORITHMS = [
    ("linear", linear_search),
    ("binary", binary_search),
    ("interpolation", interpolation_search),
]


def self_check() -> None:
    """Граничные случаи + сверка с эталоном (оператор in, list.index, bisect)."""
    for name, fn in ALGORITHMS:
        # Пустой массив: элемент не найден, сравнений нет.
        assert fn([], 1) == (-1, 0), f"{name}: пустой массив"
        # Один элемент: найден / не найден.
        assert fn([7], 7)[0] == 0, f"{name}: один элемент, ключ найден"
        assert fn([7], 3)[0] == -1, f"{name}: один элемент, ключ отсутствует"
        # Первый, последний и отсутствующие ключи (внутри и вне диапазона).
        a = [1, 3, 3, 5, 8, 13, 21]
        assert fn(a, 1)[0] == 0, f"{name}: первый элемент"
        assert fn(a, 21)[0] == len(a) - 1, f"{name}: последний элемент"
        assert fn(a, 4)[0] == -1, f"{name}: отсутствующий ключ внутри диапазона"
        assert fn(a, 100)[0] == -1, f"{name}: ключ вне диапазона"

    # Сверка с эталоном стандартной библиотеки на случайных массивах.
    rng = random.Random(0)
    for _ in range(300):
        a = sorted(rng.randint(0, 60) for _ in range(rng.randint(1, 40)))
        key = rng.randint(-5, 65)
        # Эталон присутствия ключа — bisect_left (и, эквивалентно, оператор in).
        j = bisect.bisect_left(a, key)
        present = j < len(a) and a[j] == key
        assert present == (key in a)
        for name, fn in ALGORITHMS:
            idx, cmp_count = fn(a, key)
            assert cmp_count >= 1, f"{name}: счётчик сравнений не ведётся"
            if present:
                # При дубликатах бинарный/интерполяционный могут вернуть
                # любое вхождение — проверяем значение по индексу.
                assert idx != -1 and a[idx] == key, f"{name}: ключ не найден"
            else:
                assert idx == -1, f"{name}: найден отсутствующий ключ"
        # Линейный поиск обязан возвращать первое вхождение — эталон list.index.
        if present:
            assert linear_search(a, key)[0] == a.index(key)
    print("self_check: OK")


# ---------------------------------------------------------------------------
# 4. Бенчмарк: сравнения и время от n (методика — docs/reproducibility.md)
# ---------------------------------------------------------------------------

SIZES = [1_000, 3_000, 10_000, 30_000, 100_000]
REPEATS = 5      # число повторов серии замеров (берётся медиана)
N_KEYS = 200     # число ключей в одной серии поисков


def bench(fn, a: list[int], keys: list[int]) -> float:
    """Медиана времени одной серии поисков по REPEATS запускам, с прогревом."""
    for k in keys:  # прогрев — не учитывается
        fn(a, k)
    times = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        for k in keys:
            fn(a, k)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def mean_comparisons(fn, a: list[int], keys: list[int]) -> float:
    """Среднее число сравнений ключей на один поиск."""
    return statistics.mean(fn(a, k)[1] for k in keys)


def plot_results(results: dict) -> None:
    """Строит и сохраняет графики сравнений и времени для каждого распределения."""
    for dist in ("uniform", "exponential"):
        fig, axes = plt.subplots(2, 2, figsize=(12, 9))
        fig.suptitle(f"Сравнение алгоритмов поиска (распределение: {dist})", fontsize=14)

        for col, present in enumerate((True, False)):
            status = "ключ присутствует" if present else "ключ отсутствует"
            ax_cmp = axes[0, col]
            ax_time = axes[1, col]

            for name, _ in ALGORITHMS:
                data = results[dist][present][name]
                ax_cmp.plot(data["n"], data["cmp"], marker="o", label=name)
                ax_time.plot(data["n"], data["time"], marker="s", label=name)

            ax_cmp.set_title(f"Среднее число сравнений ({status})")
            ax_cmp.set_xlabel("Размер массива n")
            ax_cmp.set_ylabel("Сравнения (лог. шкала)")
            ax_cmp.set_xscale("log")
            ax_cmp.set_yscale("log")
            ax_cmp.grid(True, which="both", linestyle="--", alpha=0.5)
            ax_cmp.legend()

            ax_time.set_title(f"Время серии из {N_KEYS} поисков ({status})")
            ax_time.set_xlabel("Размер массива n")
            ax_time.set_ylabel("Время, с (лог. шкала)")
            ax_time.set_xscale("log")
            ax_time.set_yscale("log")
            ax_time.grid(True, which="both", linestyle="--", alpha=0.5)
            ax_time.legend()

        plt.tight_layout()
        filename = f"search_{dist}.png"
        plt.savefig(filename, dpi=150)
        print(f"График сохранён в файл: {filename}")
        plt.close(fig)


def run_benchmarks(seed: int) -> None:
    rng = random.Random(seed)
    results = {
        dist: {
            present: {name: {"n": [], "cmp": [], "time": []} for name, _ in ALGORITHMS}
            for present in (True, False)
        }
        for dist in ("uniform", "exponential")
    }

    for distribution in ("uniform", "exponential"):
        print(f"\nРаспределение: {distribution}")
        for n in SIZES:
            a = make_dataset(n, distribution, rng)
            for present in (True, False):
                keys = pick_keys(a, rng, N_KEYS, present)
                label = "есть" if present else "нет"
                for name, fn in ALGORITHMS:
                    if name == "linear" and n > 30_000:
                        continue  # линейный поиск: большие n занимают минуты
                    cmp_val = mean_comparisons(fn, a, keys)
                    t_val = bench(fn, a, keys)
                    results[distribution][present][name]["n"].append(n)
                    results[distribution][present][name]["cmp"].append(cmp_val)
                    results[distribution][present][name]["time"].append(t_val)
                    print(f"  n={n:>7}  ключ {label:<4}  {name:<13}"
                          f"  сравнений={cmp_val:>10.1f}"
                          f"  t={t_val:.6f} c")

    plot_results(results)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant
    random.seed(seed)
    self_check()
    run_benchmarks(seed)


if __name__ == "__main__":
    main()