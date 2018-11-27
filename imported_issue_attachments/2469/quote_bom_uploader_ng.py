#!/usr/bin/env python2.7
# -*- coding: UTF-8 -*-

# File:         quote_bom_uplader_ng.py
# Version:
# Author:       Brian Macauley
# Email:        brian.macauley@genband.com
# Description:  script to upload Cleo file to SFDC attachment

# import libs

import os
os.environ["NLS_LANG"] = "American_America.AL32UTF8"
import os.path
import sys
import shutil
from datetime import datetime, time
import time
import uuid
import yaml
import eqdb.log as log
logger = log.eqdb_logger('root')
import cx_Oracle
from lxml import etree 
from lxml.etree import tostring
from lxml.builder import E
import pycurl
import StringIO
import eqdb.config as config
from eqdb.messages import QuoteBOM
from eqdb.translation import QuoteBOMToQuoteBomCPQ
import eqdb.database as db
from eqdb.database import *

import base64


# define global variables


# SOAP 1.1 namespaces
NS_SOAP_ENV = "{http://schemas.xmlsoap.org/soap/envelope/}"

# Salesforce namespaces
NS_SFDC_ENT = "{urn:enterprise.soap.sforce.com}"

# batch size for  query, querymore calls
batch_size = '2000'

# define classes


class HTTPClient:

    #def __init__(self):

        #self.endpoint = endpoint
        #logger = logging.getLogger("main")

    def do_request(self,  endpoint, body):

        c = pycurl.Curl()

        #if isinstance(body, etree.ElementTree):
            # serialize element tree
        #file = cStringIO.StringIO()
        #body.write(file)
        #body = file.getvalue()

        response = StringIO.StringIO()
        logger.debug("pycurl...send request")

        c.setopt(pycurl.VERBOSE, 1)  # show request info
            #c.setopt(pycurl.DEBUGFUNCTION, debug) # set a debug callback for logger
        c.setopt(c.URL, endpoint)
        c.setopt(c.HTTPHEADER, ['Content-Type: text/xml;charset=UTF-8', 'SOAPAction: ""'])
        # set gzip decompression
        c.setopt(pycurl.ENCODING, 'gzip, deflate')
        #c.setopt(pycurl.USERAGENT, USER_AGENT)
        c.setopt(pycurl.CONNECTTIMEOUT, 0)
        c.setopt(pycurl.TIMEOUT, 480)
        c.setopt(pycurl.SSL_VERIFYHOST, 0)
        c.setopt(pycurl.SSL_VERIFYPEER, 0)
        c.setopt(c.POST, 1)
        c.setopt(c.POSTFIELDS, body)
        c.setopt(c.WRITEFUNCTION, response.write)

        try:
            c.perform()
        except  pycurl.error, e:
            logger.error('Pycurl error: {0}'.format(str(e)))

        logger.debug("pycurl...received response")
        #return etree.parse(cStringIO.StringIO(response.getvalue()))
        #dump XML responses to a file
        #xml_responses.write(response.getvalue())
        return response.getvalue()

    def close_request(self):

        c = pycurl.Curl()
        c.close()

#
#==============================================================================
#


class SoapFault(Exception):
    """ a class to output SOAP fault messages"""
    faultcode = None

    faultstring = None

    faultactor = None

    def __init__(self, faultcode, faultstring, faultactor, exceptioncode,
                 exceptionmessage):
        Exception.__init__(self, faultcode, faultstring, faultactor,
                           exceptioncode, exceptionmessage)
        self.faultcode = faultcode
        self.faultstring = faultstring
        self.faultactor = faultactor
        # sfdc exception code
        self.exceptioncode = exceptioncode
        # sfdc exception code
        self.exceptionmessage = exceptionmessage


class SoapService:
    """ a class to make web service calls  using Pycurl """

    def __init__(self, endpoint=None):

        self.__client = HTTPClient()

        self.endpoint = endpoint


    def call(self, action, request, header=None):
        """ make a SOAP call using Pycurl"""

        envelope = etree.Element(NS_SOAP_ENV + "Envelope")
        if header is not None:
            envelope.append(header)
        body = etree.SubElement(envelope, NS_SOAP_ENV + "Body")
        body.append(request)

        logger.debug(tostring(envelope, pretty_print=True))

        try:

            response = self.__client.do_request(self.endpoint,
                etree.tostring(envelope)
                )
        except Exception as e:
            logger.error(str(e))

        resp = etree.parse(StringIO.StringIO(response))
        resp = resp.find(body.tag)[0]

        if resp.tag == NS_SOAP_ENV + "Fault":
            #faultcode = resp.find("faultcode")

            raise SoapFault(
                    resp.findtext("faultcode"),
                    resp.findtext("faultstring"),
                     resp.findtext("faultactor"),
                resp.xpath('//sf:exceptionCode/text()',
            namespaces={'soapenv': 'http://schemas.xmlsoap.org/soap/envelope/',
                               'sf': 'urn:enterprise.soap.sforce.com'}),
                    resp.xpath('//sf:exceptionMessage/text()',
            namespaces={'soapenv': 'http://schemas.xmlsoap.org/soap/envelope/',
                               'sf': 'urn:enterprise.soap.sforce.com'})
                    )

        return response


class SFDCService(SoapService):
    """ web service calls to custom Opportunity web service"""

    def login(self, user, pwd, token):
        """ sfdc login """

        logger.debug('user = {0}'.format(user))
        logger.debug('pwd = {0}'.format(pwd))
        logger.debug('token = {0}'.format(token))

        action = ""
        # create header...header empty for login
        header = etree.Element(NS_SOAP_ENV + "Header")
        # create request body
        request = etree.Element(NS_SFDC_ENT + "login")
        username = etree.SubElement(request, "username")
        username.text = user
        password = etree.SubElement(request, "password")
        password.text = pwd + token
        # make login call, get response
        response = self.call(action, request, header)
        # parse response into loginresult dict
        resp = etree.parse(StringIO.StringIO(response))
        loginresult = {}
        # use xpath to extract session id
        r = resp.xpath('//lr:sessionId/text()',
            namespaces={'soapenv': 'http://schemas.xmlsoap.org/soap/envelope/',
                               'lr': 'urn:enterprise.soap.sforce.com'})

        loginresult['session_id'] = r[0]
        session_id = r[0]
        # use xpath to extract serverURL

        u = resp.xpath('//lr:serverUrl/text()',
            namespaces={'soapenv': 'http://schemas.xmlsoap.org/soap/envelope/',
                               'lr': 'urn:enterprise.soap.sforce.com'})

        loginresult['server_url'] = u[0]
        self.endpoint = u[0]

        logger.debug('session_id = {0}'.format(loginresult['session_id']))

        return loginresult

    def describeSObject(self, session, sobject_type):
        """make describeSObject sfdc api call"""

        action = ""
        self.session_id = session['session_id']
        #self.endpoint = self.serverurl
        # create header
        header = etree.Element(NS_SOAP_ENV + "Header")

        packageversionheader = etree.SubElement(header,
                            NS_SFDC_ENT + "PackageVersionHeader")

        mruheader = etree.SubElement(header,
                            NS_SFDC_ENT + "MruHeader")

        sessionheader = etree.SubElement(header,
                            NS_SFDC_ENT + "SessionHeader")
        sessionid = etree.SubElement(sessionheader, "sessionId")
        sessionid.text = self.session_id

        # create request body
        request = etree.Element(NS_SFDC_ENT + "describeSObject")
        sobjecttype = etree.SubElement(request, "SObjectType")
        sobjecttype.text = sobject_type

        # make query call, get response
        response = self.call(action, request, header)

        # parse response into describesobjectresult dict
        resp = etree.parse(StringIO.StringIO(response))

        # extract data from response, create list of lists
        # use lxml iterparse
        context = None
        context = etree.iterparse(StringIO.StringIO(response),
                                  tag=NS_SFDC_ENT + "fields")

        object_data = {}
        fields = {}
        # logger.debug('elem: {0}'.format(elem))
        for action, elem in context:
            field_metadata = {}
            for child in elem.iterchildren():
                text = child.text
                #remove namespace from tag
                tag = child.tag.replace('{urn:enterprise.soap.sforce.com}', '')
                if text == None:
                    text = ''
                # if not isinstance(text, unicode):
                        # text = unicode(text, 'utf-8')
                field_metadata[tag] = text

                # logger.debug('{0}: {1}'.format(tag, text))

            fields[field_metadata['name']] = field_metadata

        logger.debug('fields: {0}'.format(fields))

        describesobjectresult = fields

        return describesobjectresult

    def describeSObjects():
        """ """
        return

    def query(self, query, batch_size):
        """ make query sfdc api call"""

        action = ""
        #self.session_id = session['session_id']
        #self.endpoint = self.serverurl
        # create header
        header = etree.Element(NS_SOAP_ENV + "Header")

        packageversionheader = etree.SubElement(header,
                            NS_SFDC_ENT + "PackageVersionHeader")

        mruheader = etree.SubElement(header,
                            NS_SFDC_ENT + "MruHeader")

        sessionheader = etree.SubElement(header,
                            NS_SFDC_ENT + "SessionHeader")
        sessionid = etree.SubElement(sessionheader, "sessionId")
        sessionid.text = self.session_id

        # create request body
        request = etree.Element(NS_SFDC_ENT + "query")
        querystring = etree.SubElement(request, "queryString")
        querystring.text = query

        # make query call, get response
        response = self.call(action, request, header)

        # parse response into queryresult dict
        resp = etree.parse(StringIO.StringIO(response))

        queryresult = {}

        # extract 'done' from response
        r = resp.xpath('//lr:done/text()',
            namespaces={'soapenv': 'http://schemas.xmlsoap.org/soap/envelope/',
                               'lr': 'urn:enterprise.soap.sforce.com'})
        queryresult['done'] = r[0]
        logger.debug('done = {0}'.format(queryresult['done']))
        # extract querylocator from response
        if queryresult['done'] == 'false':
            r = resp.xpath('//lr:queryLocator/text()',
            namespaces={'soapenv': 'http://schemas.xmlsoap.org/soap/envelope/',
                               'lr': 'urn:enterprise.soap.sforce.com'})
            queryresult['queryLocator'] = r[0]
        else:
            # if done = true, querylocator is None
            queryresult['queryLocator'] = ''

        logger.debug('query_locator = {0}'.
                         format(queryresult['queryLocator']))
        # extract size from response
        r = resp.xpath('//lr:size/text()',
            namespaces={'soapenv': 'http://schemas.xmlsoap.org/soap/envelope/',
                               'lr': 'urn:enterprise.soap.sforce.com'})
        queryresult['size'] = r[0]
        logger.debug('size = {0}'.format(queryresult['size']))

        # extract data from response, create list of dicts
        # use lxml iterparse
        context = None
        context = etree.iterparse(StringIO.StringIO(response),
                                  tag=NS_SFDC_ENT + "records")
        object_data = []
        for action, elem in context:
            object_row_d = {}
            for child in elem.iterchildren():
                text = child.text
                if text == None:
                    text = ''
                #strip namespace from tag names
                tag = child.tag.replace('{urn:sobject.enterprise.soap.sforce.com}', '')
                # ensure all data is in unicode
                if not isinstance(text, unicode):
                        text = unicode(text, 'utf-8')
                # ignore type and Id in records
                if not (child.tag == NS_SFDC_ENT + 'type' or
                        child.tag == NS_SFDC_ENT + 'Id'):

                    object_row_d[tag] = text
                    #object_row.append(text.encode('utf8'))
            object_data.append(object_row_d)
            elem.clear()
            while elem.getprevious() is not None:
                del elem.getparent()[0]
        queryresult['records'] = object_data

        return queryresult

    def queryMore(self, query_locator, batch_size):
        """ make queryMore sfdc api call"""

        action = ""
        #self.session_id = session['session_id']
        #self.endpoint = self.serverurl
        # create header
        header = etree.Element(NS_SOAP_ENV + "Header")

        packageversionheader = etree.SubElement(header,
                            NS_SFDC_ENT + "PackageVersionHeader")

        mruheader = etree.SubElement(header,
                            NS_SFDC_ENT + "MruHeader")

        sessionheader = etree.SubElement(header,
                            NS_SFDC_ENT + "SessionHeader")
        sessionid = etree.SubElement(sessionheader, "sessionId")
        sessionid.text = self.session_id

        # create request body
        request = etree.Element(NS_SFDC_ENT + "queryMore")
        querylocator = etree.SubElement(request, "queryLocator")
        querylocator.text = query_locator

        # make queryMore call, get response
        response = self.call(action, request, header)

        #logger.info(response)

        # parse response into queryresult dict
        resp = etree.parse(StringIO.StringIO(response))

        queryresult = {}

        # extract 'done' from response
        r = resp.xpath('//lr:done/text()',
            namespaces={'soapenv': 'http://schemas.xmlsoap.org/soap/envelope/',
                               'lr': 'urn:enterprise.soap.sforce.com'})

        queryresult['done'] = r[0]
        logger.debug('done = {0}'.format(queryresult['done']))

        # extract querylocator from respons
        if queryresult['done'] == 'false':
            r = resp.xpath('//lr:queryLocator/text()',
            namespaces={'soapenv': 'http://schemas.xmlsoap.org/soap/envelope/',
                               'lr': 'urn:enterprise.soap.sforce.com'})
            queryresult['queryLocator'] = r[0]
        else:
            # if done = true, querylocator is None
            queryresult['queryLocator'] = ''

        logger.debug('query_locator = {0}'.format(
                                                queryresult['queryLocator']))
        # extract size from response
        r = resp.xpath('//lr:size/text()',
            namespaces={'soapenv': 'http://schemas.xmlsoap.org/soap/envelope/',
                               'lr': 'urn:enterprise.soap.sforce.com'})
        queryresult['size'] = r[0]
        logger.debug('size = {0}'.format(queryresult['size']))

        # extract data from response, create list of lists
        # use lxml iterparse
        context = None
        context = etree.iterparse(StringIO.StringIO(response),
                                  tag=NS_SFDC_ENT + "records")

        object_data = []
        for action, elem in context:
            object_row_d = {}
            for child in elem.iterchildren():
                text = child.text
                if text == None:
                    text = ''
                #strip namespace from tagnames
                tag = child.tag.replace('{urn:sobject.enterprise.soap.sforce.com}' '')

                # ensure all data is in unicode
                if not isinstance(text, unicode):
                        text = unicode(text, 'utf-8')

                if not (child.tag == NS_SFDC_ENT + 'type' or
                        child.tag == NS_SFDC_ENT + 'Id'):

                    object_row_d[tag] = text

            object_data.append(object_row_d)
            elem.clear()
            while elem.getprevious() is not None:
                del elem.getparent()[0]
        queryresult['records'] = object_data
        #logger.info(object_data)

        return queryresult

    def getUpdated(self, session, sobject_type, startdate, enddate):
        """ make getUpdated sfdc api call"""

        action = ""
        self.session_id = session['session_id']
        #self.endpoint = self.serverurl
        # create header
        header = etree.Element(NS_SOAP_ENV + "Header")

        packageversionheader = etree.SubElement(header,
                            NS_SFDC_ENT + "PackageVersionHeader")

        mruheader = etree.SubElement(header,
                            NS_SFDC_ENT + "MruHeader")

        sessionheader = etree.SubElement(header,
                            NS_SFDC_ENT + "SessionHeader")
        sessionid = etree.SubElement(sessionheader, "sessionId")
        sessionid.text = self.session_id

        # create request body

        request = etree.Element(NS_SFDC_ENT + "getUpdated")
        sobjecttype = etree.SubElement(request, "sObjectType")
        sobjecttype.text = sobject_type
        startdate = etree.SubElement(request, "startDate")
        startdate.text = startdate
        enddate = etree.SubElement(request, "endDate")
        enddate.text = enddate

        # make getUpdated call, get response
        response = self.call(action, request, header)

        # parse response into getupdatedresult
        resp = etree.parse(StringIO.StringIO(response))

        getupdatedresult = []
        # extract ids, put in a list
        r = resp.xpath('//lr:ids/text()',
            namespaces={'soapenv': 'http://schemas.xmlsoap.org/soap/envelope/',
                               'lr': 'urn:enterprise.soap.sforce.com'})

        getupdatedresult = r
        return getupdatedresult

    def getDeleted(self, sobject_type, start_date, end_date):
        """ make getDeleted sfdc api call"""

        action = ""
        #self.session_id = session['session_id']
        #self.endpoint = self.serverurl
        # create header
        header = etree.Element(NS_SOAP_ENV + "Header")

        packageversionheader = etree.SubElement(header,
                            NS_SFDC_ENT + "PackageVersionHeader")

        mruheader = etree.SubElement(header,
                            NS_SFDC_ENT + "MruHeader")

        sessionheader = etree.SubElement(header,
                            NS_SFDC_ENT + "SessionHeader")
        sessionid = etree.SubElement(sessionheader, "sessionId")
        sessionid.text = self.session_id

        # create request body
        request = etree.Element(NS_SFDC_ENT + "getDeleted")
        sobjecttype = etree.SubElement(request, "sObjectType")
        sobjecttype.text = sobject_type
        startdate = etree.SubElement(request, "startDate")
        startdate.text = start_date
        enddate = etree.SubElement(request, "endDate")
        enddate.text = end_date

        # make getDeleted call, get response
        response = self.call(action, request, header)
        #logger.debug('getdeleted response: {0}'.format(response))
        # parse response into getDeletedresult
        resp = etree.parse(StringIO.StringIO(response))

        getdeletedresult = {}

        # use xpath to count deletedRecords
        r = resp.xpath('count(//lr:deletedRecords)',
            namespaces={'lr': 'urn:enterprise.soap.sforce.com'})
        size = int(r)
        #logger.debug('deletedrecords: {0}'.format(size))
        getdeletedresult['size'] = size

        # extract deletedRecords nodes from response and create list of lists
        context = None
        context = etree.iterparse(StringIO.StringIO(response),
                                  tag=NS_SFDC_ENT + "deletedRecords")
        object_data = []
        for action, elem in context:
            object_row = []
            for child in elem.iterchildren():
                text = child.text
                if text == None:
                    text = ''

                # ensure all data is in unicode
                if not isinstance(text, unicode):
                        text = unicode(text, 'utf-8')

                object_row.append(text)

            object_data.append(object_row)

            elem.clear()
            while elem.getprevious() is not None:
                del elem.getparent()[0]

        getdeletedresult['records'] = object_data

        return getdeletedresult

    def retrieve(self, session, field_list, sobject_type, id_list):
        """ make retrieve sfdc api call"""

        action = ""
        self.session_id = session['session_id']
        #self.endpoint = self.serverurl
        # create header
        header = etree.Element(NS_SOAP_ENV + "Header")

        packageversionheader = etree.SubElement(header,
                            NS_SFDC_ENT + "PackageVersionHeader")

        mruheader = etree.SubElement(header,
                            NS_SFDC_ENT + "MruHeader")

        sessionheader = etree.SubElement(header,
                            NS_SFDC_ENT + "SessionHeader")
        sessionid = etree.SubElement(sessionheader, "sessionId")
        sessionid.text = self.session_id

        # create request body
        request = etree.Element(NS_SFDC_ENT + "retrieve")
        fieldlist = etree.SubElement(request, "fieldList")
        fieldlist.text = field_list

        sobjecttype = etree.SubElement(request, "sObjectType")
        sobjecttype.text = sobject_type

        idlist = etree.SubElement(request, "ids")
        idlist.text = id_list

        # make retrieve call, get response
        response = self.call(action, request, header)

        # parse response retrieveresult
        resp = etree.parse(StringIO.StringIO(response))

        return resp

    def getServerTimestamp(self):
        """ make getServerTimestamp sfdc api call """

        action = ""
        #self.session_id = session['session_id']
        #self.endpoint = self.serverurl
        # create header
        header = etree.Element(NS_SOAP_ENV + "Header")

        packageversionheader = etree.SubElement(header,
                            NS_SFDC_ENT + "PackageVersionHeader")

        mruheader = etree.SubElement(header,
                            NS_SFDC_ENT + "MruHeader")

        sessionheader = etree.SubElement(header,
                            NS_SFDC_ENT + "SessionHeader")
        sessionid = etree.SubElement(sessionheader, "sessionId")
        sessionid.text = self.session_id

        # create request body
        request = etree.Element(NS_SFDC_ENT + "getServerTimestamp")

        # make query call, get response
        response = self.call(action, request, header)

        ## parse response into getservertimestampresult
        resp = etree.parse(StringIO.StringIO(response))
        getservertimestampresult = ""

        # use xpath extract timestamp from response
        r = resp.xpath('//lr:timestamp/text()',
            namespaces={'soapenv': 'http://schemas.xmlsoap.org/soap/envelope/',
                               'lr': 'urn:enterprise.soap.sforce.com'})
        getservertimestampresult = r[0]

        return getservertimestampresult


# define functions





def create_sfdc_connection(sfdc_env, logger):
    """ create a new connection to sfdc and get a session id """

    logger.info('Create SFDC connection...')
    try:
        sfdc_con = SFDCService(endpoint=sfdc_env['endpoint'])
        session = sfdc_con.login(sfdc_env['user'], sfdc_env['pwd'], sfdc_env['token'])
        logger.info("""SFDC session id: {0}""".format(session['session_id']))
        logger.info('Create SFDC connection...COMPLETE')
    except SoapFault, e:
        logger.error('sfdc error: ' + str(e))

    return sfdc_con


def read_message(filename):
    """ read xml from message """

    f = os.path.join(config.settings['mbx'], filename)
    x = open(f, 'r')
    xml = x.read()
    x.close()

    return xml


def get_messages():
    """ get messages from the mailbox"""

    mailbox = config.settings['mbx']
    messages = []
    #list files in mailbox
    for filename in os.listdir(mailbox):

        #logger.info('filename: {0}'.format(filename))
        xml = read_message(filename)
        qb = EQDBQuoteBOM()
        qb.new(filename, base64.b64encode(xml))

        messages.append(qb.id)

    return messages


def qbc_filename(qb, qbc):

    # create filename

    filename = ('quote_bom_cpq_{0}_{1}_{2}_{3}.xml'
                .format(qb.message_header['sender'],
                        qb.header['user'],
                        qbc.header['oppid'],
                        qbc.message_header['message_id']))

    return filename


def compress_data(xml):

    output = StringIO.StringIO()
    zf = zipfile.ZipFile(o, 
                        mode='w')
    zf.writestr('test.zip', xml)
    zf.close()

    return zipfile

def process_messages(messages):
    """ process each message """


    count = 0
    for m in messages:
        logger.debug('message: {0}'.format(m))
        count += 1

        # create a row object for message m
        row = session.query(EQDBQuoteBOM).get(m)
        xml = base64.b64decode(row.quote_bom_xml)

        # instantiate a QuoteBOM  message object, using EQDBQuoteBOM row data
        qb = QuoteBOM(xml)

        # update EQDB_QUOTEBOM row object
        row.message_id = qb.message_header['message_id']
        row.opportunity_id = qb.header['oppid']
        row.quote_id = qb.header['quote_number']
        row.sender = qb.message_header['sender']
        row.user = qb.header['user']
        session.commit()

        logger.debug('message_id: {0}'.format(qb.message_header['message_id']))
        logger.debug('opportunity_id: {0}'.format(qb.header['oppid']))
        logger.debug('source: {0}'.format(qb.message_header['sender']))

        # translate to quote_bom_cpq message
        qbc = QuoteBOMToQuoteBomCPQ(qb)

        logger.debug('qbc xml: {0}'.format(qbc.to_xml()))

        filename = qbc_filename(qb, qbc)
        qbc_xml = qbc.to_xml()

        row.quote_bom_cpq_name = filename
        session.commit()
        # bug in sqlalchemy...will not allow clob updates
        #due to incorrect bind param ordering
        row.quote_bom_cpq_xml = base64.b64encode(qbc_xml)
        session.commit()
        # cx_oracle routine to achieve the same result as above
        #update_clob(m, qbc_xml)
        

        #update EQDB_QUOTEBOM



    return


def send_messages():
    pass



def main():
    """ Script to upload cleo files to SFDC attachment"""


    # start message in logs
    logger.info("START--> quote_bom_uploader_ng.py...")

    # start the timing routine
    start_time = time.clock()

    # check for messages in mailbox
    messages = get_messages()

    process_messages(messages)

    

    #for message in messages:



        #create quote_bom  object

        #check opportunity_id is valid in salesforce

        #translate to quote_bom_cpq object

        #upload quote_bom_cpq message to salesforce

        #


    session.close()


    elapsed_time = (time.clock() - start_time)
    #write elapsed time message in logs
    logger.info("COMPLETE-->Elapsed Time: " + str(elapsed_time) + " seconds")

if __name__ == "__main__":
	sys.exit(main())


# TODO: testing 1...2..3