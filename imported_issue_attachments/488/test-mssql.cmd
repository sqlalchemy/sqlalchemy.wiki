@echo off
if not "%1" == "" goto ok
echo test-mssql servername dbname username password
goto finish

:ok
test-mssql.py adodbapi %1 %2 %3 %4
test-mssql.py pyodbc %1 %2 %3 %4
test-mssql.py pymssql %1 %2 %3 %4

test-mssql.py adodbapi %1 %2
test-mssql.py pyodbc %1 %2

echo This one's expected to fail
test-mssql.py pymssql %1 %2

:finish
