from sqlalchemy import *


def test():
    table = Table('user', MetaData(), Column('id', Integer, primary_key=True))
    query = table.select(for_update='read')
    assert "LOCK IN SHARE MODE" in str(query)


if __name__ == '__main__':
    test()