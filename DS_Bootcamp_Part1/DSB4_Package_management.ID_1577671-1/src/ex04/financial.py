#!/usr/bin/env python3
"""
Fetch Yahoo Finance financials for a ticker and field. Returns tuple (field_name, val1, val2, ...).
Raises if URL not found or field not in table. Uses urllib + BeautifulSoup.
"""
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup


def _make_url(ticker):
    base = 'https://finance.yahoo.com/quote/'
    return f'{base}{ticker}/financials'


def _fetch_html(url):
    req = Request(
        url,
        headers={
            'User-Agent': (
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
        },
    )
    try:
        with urlopen(req, timeout=15) as resp:
            return resp.read().decode()
    except HTTPError as e:
        raise RuntimeError(f'URL not found or error: {url}') from e
    except URLError as e:
        raise RuntimeError(f'URL not found or error: {url}') from e


def _parse_financial_row(html, field_name):
    """Find the row for field_name and return (field_name, val1, val2, ...) as tuple."""
    soup = BeautifulSoup(html, 'html.parser')

    # Yahoo often puts financial table in section with "Breakdown" or in divs.
    # Try to find a container that has both the label and values.
    # Pattern: row with first cell = field name, rest = comma-separated numbers
    text = soup.get_text()
    if field_name not in text:
        raise RuntimeError(f'Requested field not found: {field_name}')

    # Fallback: regex to find "FieldName" followed by numbers (with commas)
    # Format in page: "Total Revenue 416,161,000 416,161,000 ..." or in table cells
    pattern = re.escape(field_name) + r'\s*([\d,\-\.\s]+)'
    match = re.search(pattern, text, re.DOTALL)
    if match:
        raw = match.group(1)
        # Extract values: sequences of digits, commas, minus, dots
        values = re.findall(r'-?[\d,]+\.?\d*', raw)
        # Normalize: keep as string with commas as in example
        values = [v.strip() for v in values if v.strip()][:10]
        if not values:
            raise RuntimeError(f'Requested field not found: {field_name}')
        return (field_name,) + tuple(values)

    # Try table structure: find all rows (tr or div rows), match first cell to field_name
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

    # Try div-based layout: look for span/div containing field_name then siblings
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
    """
    Get financial table row for ticker and field.
    Returns tuple (field_name, value1, value2, ...).
    Raises if URL fails or field is missing.
    """
    time.sleep(5)
    url = _make_url(ticker)
    html = _fetch_html(url)
    return _parse_financial_row(html, field_name)


def main():
    if len(sys.argv) != 3:
        print('Usage: ./financial.py TICKER "FIELD NAME"', file=sys.stderr)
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
