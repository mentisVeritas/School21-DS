import sys


def all_stocks():
    COMPANIES = {
        'Apple': 'AAPL',
        'Microsoft': 'MSFT',
        'Netflix': 'NFLX',
        'Tesla': 'TSLA',
        'Nokia': 'NOK'
    }
    STOCKS = {
        'AAPL': 287.73,
        'MSFT': 173.79,
        'NFLX': 416.90,
        'TSLA': 724.88,
        'NOK': 3.37
    }
    args = sys.argv
    if len(args) != 2:
        return
    s = args[1]
    if ',,' in s or ', ,' in s:
        return
    parts = [p.strip() for p in s.split(',')]
    if any(len(p) == 0 for p in parts):
        return
    for expr in parts:
        expr_upper = expr.upper()
        expr_lower = expr.lower()
        is_ticker = expr_upper in STOCKS
        company_match = None
        for name in COMPANIES:
            if name.lower() == expr_lower:
                company_match = name
                break
        if is_ticker and company_match is None:
            company = None
            for name, ticker in COMPANIES.items():
                if ticker == expr_upper:
                    company = name
                    break
            print(f'{expr_upper} is a ticker symbol for {company}')
        elif company_match is not None:
            ticker = COMPANIES[company_match]
            price = STOCKS[ticker]
            print(f'{company_match} stock price is {price}')
        else:
            print(f'{expr} is an unknown company or an unknown ticker symbol')


if __name__ == '__main__':
    all_stocks()
