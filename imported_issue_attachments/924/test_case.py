import sqlalchemy as sa
assert str(sa.select([sa.func.x(3)]).order_by('x_1')) != str(sa.select([sa.func.x(3)]).order_by('x_1').order_by(None)), "order_by clause is not reset"