from sqlalchemy import *
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()
engine = create_engine("mysql://root@localhost/partition_test")

class AccountWorkflowsHistory(Base):
    __tablename__ = 'account_workflows_history'
    actual_action_time_utc = Column(DateTime, primary_key=True)
    action_result = Column(String)

Base.metadata.create_all(engine) 
metadata = MetaData()
metadata.reflect(bind=engine)
