#!/usr/bin/env python3
import timeit
import sys
from functools import reduce


def sum_squares_loop(n):
    sum = 0
    for i in range(1, n + 1):
        sum = sum + i * i
    return sum


def sum_squares_reduce(n):
    return reduce(lambda acc, i: acc + i * i, range(1, n + 1), 0)


def run_benchmark(method_name, num_calls, n):
    if method_name == 'loop':
        t = timeit.timeit(lambda: sum_squares_loop(n), number=num_calls)
    elif method_name == 'reduce':
        t = timeit.timeit(lambda: sum_squares_reduce(n), number=num_calls)
    else:
        raise ValueError(f"Unknown method: {method_name}")
    print(t)


if __name__ == '__main__':
    try:
        if len(sys.argv) >= 4:
            method = sys.argv[1]
            num_calls = int(sys.argv[2])
            n = int(sys.argv[3])
            run_benchmark(method, num_calls, n)
    except Exception as e:
        print(e)
        sys.exit(1)
