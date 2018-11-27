import os, sys
import ihooks
import warnings

possible_modules = ['adodbapi', 'pymssql', 'pyodbc']

class DBLoader (ihooks.ModuleLoader):
  def __init__ (self, modules_to_deny=[]):
    ihooks.ModuleLoader.__init__ (self)
    self.modules_to_deny = modules_to_deny
    
  def find_module_in_dir (self, name, dir, allow_packages=1):
    if name in self.modules_to_deny:
      raise ImportError, "Can't load %s" % name
    else:
      return ihooks.ModuleLoader.find_module_in_dir (self, name, dir, allow_packages)

if __name__ == '__main__':
  import warnings
  warnings.filterwarnings ("ignore")
  import sqlalchemy
  
  module_to_use = sys.argv[1]
  server_to_use, database_to_use = sys.argv[2:4]
  if len (sys.argv) > 4:
    username, password = sys.argv[4:6]
  else:
    username, password = "", ""
  
  possible_modules.remove (module_to_use)
  ihooks.install (ihooks.ModuleImporter (DBLoader (possible_modules)))
  try:
    try:
      print "Trying", module_to_use, server_to_use, database_to_use, username, password
      uri = "mssql://"
      if username:
        uri += "%s:%s@" % (username, password)
      uri+= "%s/%s" % (server_to_use, database_to_use)
      db = sqlalchemy.create_engine (uri)
      module_used = sys.modules[db.dialect.__module__].dbmodule.__name__
      
      assert module_used == module_to_use
      for server_used, database_used in db.execute ("SELECT @@SERVERNAME, DB_NAME ()"):
        break
        
      #
      # Server names aren't case-sensitive; database names are
      #
      assert server_used.upper () == server_to_use.upper ()
      assert database_used == database_to_use
    except:
      print "Failed"
    else:
      print "Succeeded"
  
  finally:
    ihooks.uninstall ()
