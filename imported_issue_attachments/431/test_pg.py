import psycopg2
conn=psycopg2.connect("dbname='ballista1' user='dbuser' password='123456'")
cur_local = conn.cursor()
cur.execute('select * from users')
print 'cur.description NOT None: ',cur.description
cur = conn.cursor('x')
cur.execute('select * from users')
print 'cur.description IS None: ',cur.description#Why == None?
#have to call fetch() to fill description
row = cur.fetchone()
cur.scroll(-1)
row = cur.fetchone()
print 'cur.description now filled:',cur.description