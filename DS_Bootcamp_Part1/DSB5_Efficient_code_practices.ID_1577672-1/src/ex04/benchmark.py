#!/usr/bin/env python3
import timeit
import random
from collections import Counter


def get_random_list():
    return [random.randint(0, 100) for _ in range(1_000_000)]


def my_count(lst):
    d = {}
    for i in range(101):
        d[i] = 0
    for x in lst:
        d[x] = d[x] + 1
    return d


def my_top(lst):
    d = my_count(lst)
    items = list(d.items())
    items.sort(key=lambda p: p[1], reverse=True)
    return dict(items[:10])


def run_benchmark():
    lst = get_random_list()
    t_my = timeit.timeit(lambda: my_count(lst), number=1)
    t_counter = timeit.timeit(lambda: Counter(lst), number=1)
    t_my_top = timeit.timeit(lambda: my_top(lst), number=1)
    t_counter_top = timeit.timeit(lambda: dict(Counter(lst).most_common(10)), number=1)
    print(f"my function: {t_my}")
    print(f"Counter: {t_counter}")
    print(f"my top: {t_my_top}")
    print(f"Counter's top: {t_counter_top}")


if __name__ == '__main__':
    try:
        run_benchmark()
    except Exception as e:
        print(e)
