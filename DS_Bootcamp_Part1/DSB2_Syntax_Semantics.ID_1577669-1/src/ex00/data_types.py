def data_types():
    a = 0
    b = ''
    c = 0.0
    d = False
    e = []
    f = {}
    g = ()
    h = set()
    types = [type(a), type(b), type(c), type(d), type(e), type(f), type(g), type(h)]
    print('[' + ', '.join(t.__name__ for t in types) + ']')


if __name__ == '__main__':
    data_types()
