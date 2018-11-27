from sqlalchemy import *
from sqlalchemy.orm import *
engine = create_engine('sqlite://')
Session = sessionmaker(bind=engine, echo_uow=True)
session = Session()
