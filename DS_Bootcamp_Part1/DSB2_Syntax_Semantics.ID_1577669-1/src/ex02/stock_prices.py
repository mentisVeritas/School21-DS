import sys


def stock_prices():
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
    company_arg = args[1]
    company_lower = company_arg.lower()
    company_match = None
    for name in COMPANIES:
        if name.lower() == company_lower:
            company_match = name
            break
    if company_match is None:
        print('Unknown company.')
        return
    ticker = COMPANIES[company_match]
    price = STOCKS[ticker]
    print(price)


if __name__ == '__main__':
    stock_prices()
