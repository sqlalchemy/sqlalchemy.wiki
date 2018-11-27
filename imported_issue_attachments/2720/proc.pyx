from libc cimport stdio

cdef extern from "Python.h":
    object PyObject_Str(object arg)
    object PyNumber_Float(object arg)
    int PyBytes_AsStringAndSize(object arg, char **ptr, Py_ssize_t *size) except -1
    object PyUnicode_Decode(char *s, Py_ssize_t size, char *encoding, char *errors)

cdef extern from "datetime.h":
    object PyDateTime_FromDateAndTime(
        int year, int month, int day,
        int hour, int minute, int second, int microsecond)
    object PyTime_FromTime(
        int hour, int minute, int second, int microsecond)
    object PyDate_FromDate(
        int year, int month, int day)

    # To invoke the macro, must declare it as int
    int PyDateTime_IMPORT
PyDateTime_IMPORT

def int_to_boolean(arg):
    """
    Convert an integer to a boolean.
    """
    cdef long l
    
    if arg is None:
        return None

    l = arg
    if l == 0:
        return True
    elif l == 1:
        return False
    else:
        raise ValueError, "int_to_boolean only accepts None, 0 or 1"

def to_str(arg):
    """
    Convert any value to its string representation.
    """
    if arg is None:
        return None
    else:
        return PyObject_Str(arg)

def to_float(arg):
    """
    Convert any value to its floating point representation.
    """
    if arg is None:
        return None
    else:
        return PyNumber_Float(arg)

def str_to_datetime(arg):
    """
    Convert an ISO string to a datetime.datetime object.
    """
    cdef unsigned int year, month, day, hour, minute, second, microsecond

    if arg is None:
        return None

    # microseconds are optional
    # 
    # TODO: this is slightly less picky than the Python version which would
    # not accept "2000-01-01 00:00:00.". I don't know which is better, but they
    # should be coherent.
    microsecond = 0
    if stdio.sscanf(arg, "%4u-%2u-%2u %2u:%2u:%2u.%6u", &year, &month, &day,
               &hour, &minute, &second, &microsecond) < 6:
        raise ValueError, "Couldn't parse datetime string: %.200r" % (arg,)

    return PyDateTime_FromDateAndTime(
        year, month, day,
        hour, minute, second, microsecond);

def str_to_time(arg):
    """
    Convert an ISO string to a datetime.time object.
    """
    cdef unsigned int hour, minute, second, microsecond

    if arg is None:
        return None

    # microseconds are optional
    # 
    # TODO: this is slightly less picky than the Python version which would
    # not accept "00:00:00.". I don't know which is better, but they
    # should be coherent.
    microsecond = 0
    if stdio.sscanf(arg, "%2u:%2u:%2u.%6u",
               &hour, &minute, &second, &microsecond) < 3:
        raise ValueError, "Couldn't parse time string: %.200r" % (arg,)

    return PyTime_FromTime(hour, minute, second, microsecond);

def str_to_date(arg):
    """
    Convert an ISO string to a datetime.date object.
    """
    cdef unsigned int year, month, day

    if arg is None:
        return None

    if stdio.sscanf(arg, "%4u-%2u-%2u", &year, &month, &day) != 3:
        raise ValueError, "Couldn't parse date string: %.200r" % (arg,)

    return PyDate_FromDate(
        year, month, day);

cdef class UnicodeResultProcessor(object):
    cdef object encoding, errors
    
    def __init__(self, encoding, errors = "strict"):
        self.encoding = encoding
        self.errors = errors

    def process(self, bytes value):
        if value is None:
            return None

        cdef char* vptr = NULL
        cdef Py_ssize_t vlen = 0

        PyBytes_AsStringAndSize(value, &vptr, &vlen)
        return PyUnicode_Decode(vptr, vlen, self.encoding, self.errors)
