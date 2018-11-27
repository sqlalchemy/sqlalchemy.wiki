from sqlalchemy.sql import table, column, select, func

orders = table('orders',
    column('region'),
    column('amount'),
    column('product'),
    column('quantity')
)


regional_sales = select([
                    orders.c.region, 
                    func.sum(orders.c.amount).label('total_sales')
                ]).group_by(orders.c.region).cte("regional_sales")


top_regions = select([regional_sales.c.region]).\
        where(
            regional_sales.c.total_sales > 
            select([
                func.sum(regional_sales.c.total_sales)/10
            ])
        ).cte("top_regions")

s = select([
            orders.c.region, 
            orders.c.product, 
            func.sum(orders.c.quantity).label("product_units"), 
            func.sum(orders.c.amount).label("product_sales")
    ]).where(orders.c.region.in_(
        select([top_regions.c.region])
    )).group_by(orders.c.region, orders.c.product)

print s
