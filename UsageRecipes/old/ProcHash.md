# ProcHash

ProcHash takes data in a nested Python structure of hashes and lists, and saves this into the database. Suppose we have two tables, Customer and Contact, with a relation allowing several Contacts for each Customer. We may receive a data structure that describes a customer, something like this:


    #!python
    data = \
    {
      'id': 123,
      'name': 'Example customer',
      'contacts':
      [   {'id':12, name='Alice'}
        {'id':23, name='Bob'}
      ](
    )
    } 


ProcHash can automatically take data of that format and save it to the database. The code would be:


    #!python
    from prochash import proc_hash
    cust = create_session().query(Customer).get(data['id']('id'))
    proc_hash(cust, data)


One application this could be useful for is saving data from [FormEncode](http://formencode.org/) into the database. The code does protect against "parameter tampering" attacks.

The module has a single method, who's signature is:


    #!python
    def proc_hash(obj, data, mapper=None, session=None):


If mapper is not specified, it is obtained from obj.mapper, which works for ActiveMapper classes. If session is not specified, it is obtained from mapper.get_session().