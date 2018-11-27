from sqlalchemy import *
metadata = BoundMetaData('oracle://schema1:password@orcl')

# Note that the last four synonyms tested *should* produce error messages
synonyms = 'simplePrivateSyn simplePublicSyn crossSchemaSyn withLinkAndOwner withLinkNoOwner publicCannotSee crossSchemaSynCannotSee throughLinkCannotSee noSuchSynonym'.split()
for syn in synonyms:
    print 'From ' + syn
    try:
        print Table(syn.lower(), metadata, autoload = True).select().execute().fetchone()[0]
    except Exception, msg:
        print repr(msg)
        print msg
    
