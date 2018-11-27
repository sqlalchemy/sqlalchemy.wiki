from sqlalchemy import create_engine
from sqlalchemy import Table, MetaData
from sqlalchemy.sql import select, func

def main():
    engine = create_engine("access://./Patch1.mdb")
    metadata = MetaData()
    metadata.bind = engine

    # bug 1 - reflection fails due to missing Currency type
    sales = Table('Sales', metadata, autoload = True)

    items = Table('Items', metadata, autoload = True)
        
    # bug 2 - fails on func.count when printing (or running)
    sql = select([sales.c.ID_Code, func.sum(sales.c.Amount).label('total')],
                 from_obj = [items.join(sales)]).group_by(sales.c.ID_Code)
    print sql

    conn = engine.connect()

    # bug 3 - need to use 'INNER JOIN' for MS Access 97
    # not sure if this effects Access 2000 or higher
    results = conn.execute(sql).fetchall()
    
    for row in results:
        print row
    
    conn.close()
    
if __name__ == '__main__':
    main()
    