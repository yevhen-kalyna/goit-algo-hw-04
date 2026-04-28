"""
Завдання 3. Порівняння алгоритмів сортування: insertion / merge / Timsort.

Запуск:
    python task3.py
    python task3.py --csv results.csv     # додатково зберегти у CSV

Метрика — мінімальний час із N прогонів через timeit.Timer.repeat()
(min нівелює шум GC та планувальника ОС, як рекомендує сама документація timeit).
"""

from __future__ import annotations

import argparse
import csv
import random
import sys
import timeit
from typing import Callable, Iterable, List, Tuple

# ---------------------------- Алгоритми ---------------------------------- #


def insertion_sort(arr: List[int]) -> List[int]:
    """Класичне сортування вставками. O(n) у кращому, O(n^2) у середньому/гіршому."""
    a = arr.copy()
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a


def merge_sort(arr: List[int]) -> List[int]:
    """Рекурсивне сортування злиттям. O(n log n) у всіх випадках."""
    if len(arr) <= 1:
        return arr.copy()
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return _merge(left, right)


def _merge(left: List[int], right: List[int]) -> List[int]:
    result: List[int] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    if i < len(left):
        result.extend(left[i:])
    if j < len(right):
        result.extend(right[j:])
    return result


def timsort(arr: List[int]) -> List[int]:
    """Вбудоване Python-сортування. Гібрид merge + insertion, реалізований на C."""
    return sorted(arr)


# ---------------------------- Дані --------------------------------------- #


def gen_random(n: int) -> List[int]:
    return [random.randint(0, 1_000_000) for _ in range(n)]


def gen_sorted(n: int) -> List[int]:
    return list(range(n))


def gen_reversed(n: int) -> List[int]:
    return list(range(n, 0, -1))


def gen_nearly_sorted(n: int) -> List[int]:
    """Майже відсортований масив: ~n/50 випадкових свопів."""
    arr = list(range(n))
    swaps = max(1, n // 50)
    for _ in range(swaps):
        i = random.randint(0, n - 1)
        j = random.randint(0, n - 1)
        arr[i], arr[j] = arr[j], arr[i]
    return arr


# ---------------------------- Бенчмарк ----------------------------------- #


def measure(
    sort_fn: Callable[[List[int]], List[int]],
    data: List[int],
    repeats: int = 3,
) -> float:
    """Мінімальний час одного сортування серед `repeats` прогонів (секунди)."""
    timer = timeit.Timer(lambda: sort_fn(data))
    return min(timer.repeat(repeat=repeats, number=1))


def fmt_ms(seconds: float | None) -> str:
    if seconds is None:
        return "skipped"
    return f"{seconds * 1000:.3f} ms"


def run_benchmarks(sizes: Iterable[int], skip_insertion_above: int) -> List[dict]:
    random.seed(42)
    datasets = [
        ("random", gen_random),
        ("sorted", gen_sorted),
        ("reversed", gen_reversed),
        ("nearly_sorted", gen_nearly_sorted),
    ]
    algorithms: List[Tuple[str, Callable[[List[int]], List[int]]]] = [
        ("insertion_sort", insertion_sort),
        ("merge_sort", merge_sort),
        ("timsort", timsort),
    ]

    rows: List[dict] = []
    print(f"{'dataset':<14}{'n':>8}  "
          + "  ".join(f"{name:>16}" for name, _ in algorithms))
    print("-" * 80)

    for ds_name, gen in datasets:
        for n in sizes:
            data = gen(n)
            row = {"dataset": ds_name, "n": n}
            line = f"{ds_name:<14}{n:>8}  "
            for alg_name, fn in algorithms:
                # На випадкових/обернених масивах insertion_sort зростає квадратично.
                # Щоб бенчмарк не блокувався хвилинами, обрізаємо його за порогом.
                if (
                    fn is insertion_sort
                    and n > skip_insertion_above
                    and ds_name in ("random", "reversed")
                ):
                    row[alg_name] = None
                    line += f"{'skipped':>16}  "
                    continue
                t = measure(fn, data, repeats=3)
                row[alg_name] = t
                line += f"{fmt_ms(t):>16}  "
            print(line)
            rows.append(row)

    return rows


def write_csv(path: str, rows: List[dict]) -> None:
    if not rows:
        return
    fieldnames = ["dataset", "n", "insertion_sort", "merge_sort", "timsort"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                "dataset": row["dataset"],
                "n": row["n"],
                "insertion_sort": "" if row.get("insertion_sort") is None
                                  else f"{row['insertion_sort']:.6f}",
                "merge_sort": f"{row['merge_sort']:.6f}",
                "timsort": f"{row['timsort']:.6f}",
            })
    print(f"\n[OK] Результати збережено у {path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Бенчмарк insertion / merge / Timsort.")
    parser.add_argument(
        "--sizes",
        type=int,
        nargs="+",
        default=[100, 500, 1_000, 5_000, 10_000, 50_000],
        help="Розміри масивів для тестування",
    )
    parser.add_argument(
        "--skip-insertion-above",
        type=int,
        default=10_000,
        help="Не запускати insertion_sort на random/reversed понад цей n (надто повільно)",
    )
    parser.add_argument(
        "--csv",
        type=str,
        default=None,
        help="Шлях до CSV-файлу для збереження результатів",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rows = run_benchmarks(
        sizes=args.sizes,
        skip_insertion_above=args.skip_insertion_above,
    )
    if args.csv:
        write_csv(args.csv, rows)
    print("\nЧас — мінімум серед 3 прогонів (timeit). Висновки — у README.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
