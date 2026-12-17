"""Сравнивает время операций с началом list, deque и связного списка."""

from collections import deque
from pathlib import Path
from statistics import median
from timeit import repeat

from src.lab04.io_txt_csv import write_csv
from src.lab10.linked_list import ll_prepend


# Сравниваем, сколько времени нужно, чтобы опустошить list через pop(0) и deque через popleft().
# Перед каждым из трёх замеров заново наполняем очередь, затем берём медиану.
def bench_queue(n: int) -> tuple[float, float]:
    context = {"n": n, "deque": deque}
    list_times = repeat(
        "items.pop(0)", setup="items = list(range(n))",
        globals=context, number=n, repeat=3,
    )
    deque_times = repeat(
        "items.popleft()", setup="items = deque(range(n))",
        globals=context, number=n, repeat=3,
    )
    return median(list_times), median(deque_times)


# Сравниваем n вставок в начало list с n вызовами ll_prepend.
# Каждый замер начинаем с пустой структуры. Время подготовки в замер не входит.
def bench_prepend(n: int) -> tuple[float, float]:
    list_times = repeat(
        "items.insert(0, 1)", setup="items = []", number=n, repeat=3,
    )
    linked_times = repeat(
        "head = ll_prepend(head, 1)", setup="head = None",
        globals={"ll_prepend": ll_prepend}, number=n, repeat=3,
    )
    return median(list_times), median(linked_times)


# Запускаем оба сравнения для 10 000 и 100 000 операций.
# Печатаем времена и их отношение, затем записываем строки в CSV.
def main() -> None:
    path = Path(__file__).resolve().parents[2] / "data" / "lab10" / "bench.csv"
    rows = []
    print(f"{'Операция':<21} {'n':>7} {'list, с':>12} {'deque/LL, с':>12} {'list/альт.':>11}")
    print("-" * 67)
    for operation, benchmark in (("Очередь", bench_queue), ("Вставка в начало", bench_prepend)):
        for n in (10_000, 100_000):
            list_time, alternative_time = benchmark(n)
            ratio = list_time / alternative_time
            rows.append((operation, n, f"{list_time:.9f}", f"{alternative_time:.9f}", f"{ratio:.3f}"))
            print(f"{operation:<21} {n:>7} {list_time:>12.6f} {alternative_time:>12.6f} {ratio:>10.2f}x")
    write_csv(rows, path, header=("operation", "n", "list_sec", "alternative_sec", "ratio"))
    print("\nCSV: data/lab10/bench.csv")


if __name__ == "__main__":
    main()
