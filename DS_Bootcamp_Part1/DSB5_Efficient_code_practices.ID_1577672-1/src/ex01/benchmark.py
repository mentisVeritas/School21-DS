#!/usr/bin/env python3
import timeit


def get_emails():
    base = [
        'john@gmail.com',
        'james@gmail.com',
        'alice@yahoo.com',
        'anna@live.com',
        'philipp@gmail.com',
    ]
    return base * 5


def is_gmail(email):
    return email.endswith('@gmail.com')


def loop_approach(emails):
    result = []
    for email in emails:
        if is_gmail(email):
            result.append(email)
    return result


def list_comprehension_approach(emails):
    return [email for email in emails if is_gmail(email)]


def map_approach(emails):
    return list(filter(None, map(lambda e: e if is_gmail(e) else None, emails)))


def run_benchmark():
    emails = get_emails()
    n = 90_000_000
    time_loop = timeit.timeit(lambda: loop_approach(emails), number=n)
    time_lc = timeit.timeit(lambda: list_comprehension_approach(emails), number=n)
    time_map = timeit.timeit(lambda: map_approach(emails), number=n)
    times = [
        ('loop', time_loop),
        ('list_comprehension', time_lc),
        ('map', time_map),
    ]
    best = min(times, key=lambda x: x[1])
    if best[0] == 'loop':
        print("it is better to use a loop")
    elif best[0] == 'list_comprehension':
        print("it is better to use a list comprehension")
    else:
        print("it is better to use a map")
    sorted_times = sorted([time_loop, time_lc, time_map])
    print(f"{sorted_times[0]} vs {sorted_times[1]} vs {sorted_times[2]}")


if __name__ == '__main__':
    try:
        run_benchmark()
    except Exception as e:
        print(e)
