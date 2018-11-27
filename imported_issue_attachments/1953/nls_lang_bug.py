#!/usr/bin/env python2.5
import os
from sqlalchemy import create_engine

os.environ["NLS_LANG"] = "GERMAN"

engine = create_engine('oracle://ad_monitor_web:pass@test3')
print engine.execute("SELECT 0.1 FROM dual").fetchall()
