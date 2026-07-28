#!/usr/bin/env python3
import sys
import time
import requests
from bs4 import BeautifulSoup


def main():
    if len(sys.argv) != 3:
        print("Usage: ./financial.py 'TICKER' 'FIELD'")
        sys.exit(1)

    ticker = sys.argv[1].upper()
    field_name = sys.argv[2]

    time.sleep(5)

    url = f"https://finance.yahoo.com/quote/{ticker}/financials"

    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Fedora; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        raise Exception(f"Invalid ticker '{ticker}' or URL does not exist.")

    soup = BeautifulSoup(response.text, 'html.parser')

    rows = soup.find_all('div', attrs={'data-test': 'fin-row'})

    target_row = None
    for row in rows:
        if row.find('div', title=field_name) or row.find('span', string=field_name):
            target_row = row
            break

    if not target_row:
        for row in soup.find_all('div', role='row'):
            if field_name in row.get_text():
                target_row = row
                break

    if not target_row:
        raise Exception(f"Field '{field_name}' not found for ticker '{ticker}'.")

    cols = target_row.find_all('div', attrs={'data-test': 'fin-col'})

    if not cols:
        cols = target_row.find_all('div')[1:]  # Пропускаем первый (название поля)

    data = [field_name]
    for col in cols:
        val = col.get_text(strip=True)
        if val:
            data.append(val)

    result = tuple(data)
    print(result)
    return result


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(e)
        sys.exit(1)
