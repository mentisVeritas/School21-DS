#!/usr/bin/env python3
import sys

if sys.platform == 'win32':
    import os
    import psutil
else:
    import resource


def read_lines(filepath):
    with open(filepath, 'r') as f:
        for line in f:
            yield line


def get_peak_memory_gb():
    if sys.platform == 'win32':
        process = psutil.Process(os.getpid())
        return process.memory_info().peak_wset / (1024 ** 3)
    rusage = resource.getrusage(resource.RUSAGE_SELF)
    if sys.platform == 'darwin':
        return rusage.ru_maxrss / (1024 ** 3)
    return rusage.ru_maxrss * 1024 / (1024 ** 3)


def get_cpu_time_seconds():
    if sys.platform == 'win32':
        process = psutil.Process(os.getpid())
        times = process.cpu_times()
        return times.user + times.system
    rusage = resource.getrusage(resource.RUSAGE_SELF)
    return rusage.ru_utime + rusage.ru_stime


if __name__ == '__main__':
    try:
        if len(sys.argv) < 2:
            raise SystemExit("Usage: generator.py <path_to_ratings.csv>")
        filepath = sys.argv[1]
        gen = read_lines(filepath)
        for _ in gen:
            pass
        peak_gb = get_peak_memory_gb()
        cpu_time = get_cpu_time_seconds()
        print(f"Peak Memory Usage = {peak_gb:.3f} GB")
        print(f"User Mode Time + System Mode Time = {cpu_time:.2f}s")
    except Exception as e:
        print(e)
        sys.exit(1)
