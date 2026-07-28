#!/usr/bin/env python3
import timeit
import sys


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


def filter_approach(emails):
    return list(filter(is_gmail, emails))


def run_benchmark(method_name, num_calls):
    emails = get_emails()
    if method_name == 'loop':
        t = timeit.timeit(lambda: loop_approach(emails), number=num_calls)
    elif method_name == 'list_comprehension':
        t = timeit.timeit(lambda: list_comprehension_approach(emails), number=num_calls)
    elif method_name == 'map':
        t = timeit.timeit(lambda: map_approach(emails), number=num_calls)
    elif method_name == 'filter':
        t = timeit.timeit(lambda: filter_approach(emails), number=num_calls)
    else:
        raise ValueError(f"Unknown method: {method_name}")
    print(t)


if __name__ == '__main__':
    try:
        if len(sys.argv) >= 3:
            method = sys.argv[1]
            num_calls = int(sys.argv[2])
            run_benchmark(method, num_calls)
    except Exception as e:
        print(e)
        sys.exit(1)
