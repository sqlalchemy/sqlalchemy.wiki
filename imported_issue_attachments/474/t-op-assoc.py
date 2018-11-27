from sqlalchemy import *
import operator

t = table('table', column('col1'))

for (opfunc, sqlop) in [
    (operator.add, '+'),
    (operator.mul, '*'),
    (operator.sub, '-'),
    (operator.div, '/'),
]:

    for (left, right, expected) in [
#        ('a', 'b',                 "a %s b"    % sqlop),   #not usable, keep for completeness
        ('a', t.c.col1,             "a %s col1" % sqlop),
        ('a', literal('b'),         "a %s 'b'"  % sqlop),

        (t.c.col1, 'b',             "col1 %s b"     % sqlop),
        (t.c.col1, literal('b'),    "col1 %s 'b'"   % sqlop),
        (t.c.col1, t.c.col1,        "col1 %s col1"  % sqlop),

        (literal('a'), 'b',          "'a' %s b"     % sqlop),
        (literal('a'), t.c.col1,     "'a' %s col1"  % sqlop),
        (literal('a'), literal('b'), "'a' %s col1"  % sqlop),

##   ~same with int's - maybe not needed
##      (11,  22,          "11 %s 22"  % sqlop),   #not usable, keep for completeness
##      ('a', 22,          "a %s 22"   % sqlop),   #not usable, keep for completeness
##      (11,  'b',         "11 %s b"   % sqlop),   #not usable, keep for completeness
#       (11, t.c.col1,     "11 %s col1"% sqlop),
#       (11, literal(22),  "11 %s 22"  % sqlop),
#       (t.c.col1, 22,     "col1 %s 22"% sqlop),
#       (literal( 11), literal( 22), "11 %s 22" % sqlop),

    ]:
        try:
            result = str(opfunc( left, right))          #this result is _very_ diferent from expected...
            print '%-12s >>>>>>>>' % expected, result
        except TypeError, e:
            print '%-12s !!!!!!!!' % expected, e
        #else:
        #    assert result == expected


# XXX for items of type string - and literal('abc') should also be string -
#     operator + should use || on all of these - on dialects where || means string-concat

output_with_reverse_ops_defined = '''
a + col1     >>>>>>>> :table_col1 + "table".col1
a + 'b'      >>>>>>>> :literal + :liter_1
col1 + b     >>>>>>>> "table".col1 + :table_col1
col1 + 'b'   >>>>>>>> "table".col1 + :literal
col1 + col1  >>>>>>>> "table".col1 + "table".col1
'a' + b      >>>>>>>> :literal + :liter_1
'a' + col1   >>>>>>>> :literal + "table".col1
'a' + col1   >>>>>>>> :literal + :liter_1
a * col1     >>>>>>>> :table_col1 * "table".col1
a * 'b'      >>>>>>>> :literal * :liter_1
col1 * b     >>>>>>>> "table".col1 * :table_col1
col1 * 'b'   >>>>>>>> "table".col1 * :literal
col1 * col1  >>>>>>>> "table".col1 * "table".col1
'a' * b      >>>>>>>> :literal * :liter_1
'a' * col1   >>>>>>>> :literal * "table".col1
'a' * col1   >>>>>>>> :literal * :liter_1
a - col1     >>>>>>>> :table_col1 - "table".col1
a - 'b'      >>>>>>>> :literal - :liter_1
col1 - b     >>>>>>>> "table".col1 - :table_col1
col1 - 'b'   >>>>>>>> "table".col1 - :literal
col1 - col1  >>>>>>>> "table".col1 - "table".col1
'a' - b      >>>>>>>> :literal - :liter_1
'a' - col1   >>>>>>>> :literal - "table".col1
'a' - col1   >>>>>>>> :literal - :liter_1
a / col1     >>>>>>>> :table_col1 / "table".col1
a / 'b'      >>>>>>>> :literal / :liter_1
col1 / b     >>>>>>>> "table".col1 / :table_col1
col1 / 'b'   >>>>>>>> "table".col1 / :literal
col1 / col1  >>>>>>>> "table".col1 / "table".col1
'a' / b      >>>>>>>> :literal / :liter_1
'a' / col1   >>>>>>>> :literal / "table".col1
'a' / col1   >>>>>>>> :literal / :liter_1
'''

output_ver_0_3_4 = '''
a + col1     !!!!!!!! cannot concatenate 'str' and '_ColumnClause' objects
a + 'b'      !!!!!!!! cannot concatenate 'str' and '_BindParamClause' objects
col1 + b     >>>>>>>> table.col1 + :table_col1
col1 + 'b'   >>>>>>>> table.col1 + :literal
col1 + col1  >>>>>>>> table.col1 + table.col1
'a' + b      >>>>>>>> :literal + :liter_1
'a' + col1   >>>>>>>> :literal + table.col1
'a' + col1   >>>>>>>> :literal + :liter_1
a * col1     !!!!!!!! can't multiply sequence by non-int
a * 'b'      !!!!!!!! can't multiply sequence by non-int
col1 * b     >>>>>>>> table.col1 * :table_col1
col1 * 'b'   >>>>>>>> table.col1 * :literal
col1 * col1  >>>>>>>> table.col1 * table.col1
'a' * b      >>>>>>>> :literal * :liter_1
'a' * col1   >>>>>>>> :literal * table.col1
'a' * col1   >>>>>>>> :literal * :liter_1
a - col1     !!!!!!!! unsupported operand type(s) for -: 'str' and '_ColumnClause'
a - 'b'      !!!!!!!! unsupported operand type(s) for -: 'str' and '_BindParamClause'
col1 - b     >>>>>>>> table.col1 - :table_col1
col1 - 'b'   >>>>>>>> table.col1 - :literal
col1 - col1  >>>>>>>> table.col1 - table.col1
'a' - b      >>>>>>>> :literal - :liter_1
'a' - col1   >>>>>>>> :literal - table.col1
'a' - col1   >>>>>>>> :literal - :liter_1
a / col1     !!!!!!!! unsupported operand type(s) for /: 'str' and '_ColumnClause'
a / 'b'      !!!!!!!! unsupported operand type(s) for /: 'str' and '_BindParamClause'
col1 / b     >>>>>>>> table.col1 / :table_col1
col1 / 'b'   >>>>>>>> table.col1 / :literal
col1 / col1  >>>>>>>> table.col1 / table.col1
'a' / b      >>>>>>>> :literal / :liter_1
'a' / col1   >>>>>>>> :literal / table.col1
'a' / col1   >>>>>>>> :literal / :liter_1
'''

