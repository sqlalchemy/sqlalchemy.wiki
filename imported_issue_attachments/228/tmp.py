    def convert_bind_param(self, value, dialect):
        """ convert from database value to python value """
        if value is None:
            return None
        elif value == True:
            return 1
        elif value == False:
            return 0
        else:
            # raise error?
            pass
    def convert_result_value(self, value, dialect):
        """ convert from database value to python value """
        if value is None:
            return None
        elif value == 1:
            return True
        elif value == 0:
            return False
        else:
            # raise error?
            pass
