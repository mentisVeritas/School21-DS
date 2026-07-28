import sys


def ticker_symbols():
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
    ticker_arg = args[1]
    ticker_upper = ticker_arg.upper()
    if ticker_upper not in STOCKS:
        print('Unknown ticker')
        return
    company = None
    for name, sym in COMPANIES.items():
        if sym == ticker_upper:
            company = name
            break
    price = STOCKS[ticker_upper]
    print(f'{company} {price}')


if __name__ == '__main__':
    ticker_symbols()
