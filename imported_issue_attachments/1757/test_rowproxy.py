from sqlalchemy.engine import RowProxy

class MyList(object):
    def __init__(self, l):
        self.l = l

    def __len__(self):
        return len(self.l)

    def __getitem__(self, i):
        return list.__getitem__(self.l, i)

proxy = RowProxy(object(), MyList(['value']), [None], {'key': (None, 0)})
assert list(proxy) == ['value']
assert proxy[0] == 'value'
assert proxy['key'] == 'value'
