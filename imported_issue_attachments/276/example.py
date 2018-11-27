from sqlalchemy import *

database = create_engine('mysql://root@localhost/sa', echo=True )
rdb_schema = BoundMetaData(database)

PersonTable = Table(
    'Person',
    rdb_schema,
    autoload = True 
    )

TeacherTable = Table(
    'Teacher',
    rdb_schema,
    autoload = True
    )

class Person(object): pass
class Teacher(object): pass

person_mapper = mapper( Person, PersonTable )
mapper( Teacher, TeacherTable,
        properties = { 'person' : relation( person_mapper, backref="teacher")} )

def create():
    p = Person()
    p.first_name = "Dodger"

    t = Teacher()
    t.person = p
try:
    create()
except:
    import traceback
    traceback.print_exc()

# the tables get loaded twice, because its matching to a lower case table name on the fk references
# prints ["Person", "person", "Teacher", "teacher"]

# oddly the issue is solved by creating the table objects with lower case names
print rdb_schema.tables.keys()

    



