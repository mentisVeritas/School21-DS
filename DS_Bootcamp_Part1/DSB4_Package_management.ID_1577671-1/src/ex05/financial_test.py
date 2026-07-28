#!/usr/bin/env python3
"""
PyTest tests for financial.py (ex03). Mocks HTTP and sleep for speed.
"""
import os
import sys
from unittest import mock

import pytest

# Import from ex03
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'ex03'))
import financial


# --- Tests for _make_url ---


def test_make_url_returns_string():
    result = financial._make_url('MSFT')
    assert isinstance(result, str)


def test_make_url_contains_ticker():
    result = financial._make_url('AAPL')
    assert 'AAPL' in result


def test_make_url_ends_with_financials():
    result = financial._make_url('MSFT')
    assert result.endswith('/financials')


# --- Tests for _parse_financial_row ---


def test_parse_financial_row_returns_tuple():
    html = '<body>Total Revenue 100,000 200,000</body>'
    result = financial._parse_financial_row(html, 'Total Revenue')
    assert isinstance(result, tuple)


def test_parse_financial_row_correct_field_and_values():
    html = '<body>Total Revenue 134,249,000 125,843,000 110,360,000</body>'
    result = financial._parse_financial_row(html, 'Total Revenue')
    assert result[0] == 'Total Revenue'
    assert len(result) >= 2
    assert any('134' in str(v) for v in result[1:])


def test_parse_financial_row_raises_when_field_missing():
    html = '<body>Other Stuff 1,000 2,000</body>'
    with pytest.raises(RuntimeError, match='Requested field not found'):
        financial._parse_financial_row(html, 'Total Revenue')


def test_parse_financial_row_table_structure():
    html = '''
    <table>
      <tr><th>Total Revenue</th><td> 100 </td><td> 200 </td></tr>
    </table>
    '''
    result = financial._parse_financial_row(html, 'Total Revenue')
    assert result[0] == 'Total Revenue'
    assert len(result) >= 2
    assert all(isinstance(x, str) for x in result)


# --- Tests for get_financial_data ---


def test_get_financial_data_returns_tuple():
    html = 'Total Revenue 1,000 2,000'
    with mock.patch.object(financial, '_fetch_html', return_value=html), \
         mock.patch.object(financial, 'time') as mtime:
        mtime.sleep = lambda x: None
        result = financial.get_financial_data('MSFT', 'Total Revenue')
    assert isinstance(result, tuple)


def test_get_financial_data_total_revenue_content():
    html = 'Total Revenue 134,249,000 125,843,000'
    with mock.patch.object(financial, '_fetch_html', return_value=html), \
         mock.patch.object(financial, 'time') as mtime:
        mtime.sleep = lambda x: None
        result = financial.get_financial_data('MSFT', 'Total Revenue')
    assert result[0] == 'Total Revenue'
    assert len(result) >= 2


def test_get_financial_data_invalid_ticker_raises():
    with mock.patch.object(financial, '_fetch_html', side_effect=RuntimeError('URL not found')), \
         mock.patch.object(financial, 'time') as mtime:
        mtime.sleep = lambda x: None
        with pytest.raises(RuntimeError):
            financial.get_financial_data('INVALID999', 'Total Revenue')


def test_get_financial_data_invalid_field_raises():
    html = '<body>Cost of Revenue 50,000</body>'
    with mock.patch.object(financial, '_fetch_html', return_value=html), \
         mock.patch.object(financial, 'time') as mtime:
        mtime.sleep = lambda x: None
        with pytest.raises(RuntimeError, match='Requested field not found'):
            financial.get_financial_data('MSFT', 'Nonexistent Field XYZ')
