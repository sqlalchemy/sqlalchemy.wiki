from sqlalchemy import *
metadata = BoundMetaData('oracle://schema1:password@eqdev')
children = Table('child', metadata, autoload=True, owner='schema1')
