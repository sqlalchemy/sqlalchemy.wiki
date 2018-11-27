# Monkey Patch
from sqlalchemy import sql

def patch_order_by():
    metodo_original = sql._SelectBaseMixin.order_by

    def order_by_patch(self, *clauses):
        metodo_original(self, *clauses)
        if len(self.order_by_clause.clauses) > 1:
            if self.order_by_clause.clauses[0] == self.order_by_clause.clauses[1]:
                self.order_by_clause.clauses.remove(1)
    sql._SelectBaseMixin.order_by = order_by_patch

patch_order_by()
