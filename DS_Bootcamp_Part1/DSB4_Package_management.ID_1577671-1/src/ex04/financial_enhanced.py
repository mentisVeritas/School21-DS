#!/usr/bin/env python3
"""
Same as financial.py but using requests instead of urllib for HTTP.
No time.sleep(5). Used for profiling comparison.
"""
import re
import sys

import requests
from bs4 import BeautifulSoup


def _make_url(ticker):
    base = 'https://finance.yahoo.com/quote/'
    return f'{base}{ticker}/financials'


def _fetch_html(url):
    headers = {
        'User-Agent': (
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
            'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
    }
    resp = requests.get(url, headers=headers, timeout=15)
    if resp.status_code != 200:
        raise RuntimeError(f'URL not found or error: {url}')
    return resp.text


def _parse_financial_row(html, field_name):
    """Find the row for field_name and return (field_name, val1, val2, ...) as tuple."""
    soup = BeautifulSoup(html, 'html.parser')

    text = soup.get_text()
    if field_name not in text:
        raise RuntimeError(f'Requested field not found: {field_name}')

    pattern = re.escape(field_name) + r'\s*([\d,\-\.\s]+)'
    match = re.search(pattern, text, re.DOTALL)
    if match:
        raw = match.group(1)
        values = re.findall(r'-?[\d,]+\.?\d*', raw)
        values = [v.strip() for v in values if v.strip()][:10]
        if not values:
            raise RuntimeError(f'Requested field not found: {field_name}')
        return (field_name,) + tuple(values)

    for table in soup.find_all('table'):
        for row in table.find_all('tr'):
            cells = row.find_all(['td', 'th'])
            if not cells:
                continue
            first_text = cells[0].get_text(strip=True)
            if first_text != field_name:
                continue
            values = [c.get_text(strip=True) for c in cells[1:]]
            if values:
                return (field_name,) + tuple(values)

    for tag in soup.find_all(string=re.compile(re.escape(field_name))):
        parent = tag.parent
        if parent is None:
            continue
        row_cells = []
        if parent.name in ('td', 'th'):
            row_cells.append(parent.get_text(strip=True))
            for sib in parent.find_next_siblings():
                row_cells.append(sib.get_text(strip=True))
        if len(row_cells) > 1:
            return (field_name,) + tuple(row_cells[1:])

    raise RuntimeError(f'Requested field not found: {field_name}')


def get_financial_data(ticker, field_name):
    """Get financial table row for ticker and field. Uses requests for HTTP."""
    url = _make_url(ticker)
    html = _fetch_html(url)
    return _parse_financial_row(html, field_name)


def main():
    if len(sys.argv) != 3:
        print('Usage: ./financial_enhanced.py TICKER "FIELD NAME"', file=sys.stderr)
        sys.exit(1)
    ticker = sys.argv[1].strip()
    field_name = sys.argv[2].strip()
    try:
        result = get_financial_data(ticker, field_name)
        print(result)
    except Exception as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
