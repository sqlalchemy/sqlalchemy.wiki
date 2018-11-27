class _CompareMixin(object):
    ....
###################### ticket 476
    def in_(self, *other):
        if len(other) == 0:
            return self.__eq__(None)
        elif len(other) == 1:
            o = other[0]
            if sql._is_literal(o) or isinstance( o, sql._CompareMixin):
                return self.__eq__( o)    #single item -> ==
            else:
                assert hasattr( o, '_selectable')   #better check?
                return self._compare( 'IN', o, negate='NOT IN')   #single selectable

        args = []
        for o in other:
            if not sql._is_literal(o):
                if not isinstance( o, sql._CompareMixin):
                    raise sql.exceptions.InvalidRequestError( "in() function accepts either non-selectable values, or a single selectable: "+repr(o) )
            else:
                o = self._bind_param(o)
            args.append(o)
        return self._compare( 'IN', sql.ClauseList( parens=True, *args), negate='NOT IN')

##################### ticket 475
    def startswith(self, other):
        perc = isinstance(other,(str,unicode)) and '%' or sql.literal('%',type= sqltypes.String)
        return self._compare('LIKE', other + perc)
    def endswith(self, other):
        if isinstance(other,(str,unicode)): po = '%' + other
        else:
            po = sql.literal('%', type= sqltypes.String) + other
            po.type = sqltypes.to_instance( sqltypes.String)     #force!
        return self._compare('LIKE', po)

###################### ticket 474:
    def __radd__(self, other):
        return self._bind_param(other)._operate('+', self)
    def __rsub__(self, other):
        return self._bind_param(other)._operate('-', self)
    def __rmul__(self, other):
        return self._bind_param(other)._operate('*', self)
    def __rdiv__(self, other):
        return self._bind_param(other)._operate('/', self)

    ...
