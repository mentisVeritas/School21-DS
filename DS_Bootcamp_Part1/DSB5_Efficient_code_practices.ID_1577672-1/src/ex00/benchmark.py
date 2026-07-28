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


def loop_approach(emails):
    result = []
    for email in emails:
        if email.endswith('@gmail.com'):
            result.append(email)
    return result


def list_comprehension_approach(emails):
    return [email for email in emails if email.endswith('@gmail.com')]


def run_benchmark():
    emails = get_emails()
    n = 90_000_000
    time_loop = timeit.timeit(
        lambda: loop_approach(emails),
        number=n,
    )
    time_lc = timeit.timeit(
        lambda: list_comprehension_approach(emails),
        number=n,
    )
    if time_lc <= time_loop:
        print("it is better to use a list comprehension")
    else:
        print("it is better to use a loop")
    times = sorted([time_loop, time_lc])
    print(f"{times[0]} vs {times[1]}")


if __name__ == '__main__':
    try:
        run_benchmark()
    except Exception as e:
        print(e)
