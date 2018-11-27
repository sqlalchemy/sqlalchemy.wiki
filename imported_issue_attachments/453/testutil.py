#$Id: testutil.py 799 2007-02-01 14:43:09Z sdobrev $

class Config:
    def __str__(me):
        return ', '.join( '%s=%s' % (k,getattr(me,k))
                for k in dir(me)
                if not k.startswith('_') and not callable( getattr(me,k)) )

    #generate = []
    #prnname = ...


def getopt( help, config):
    import sys
    for h in ['help', '-h', '--help']:
        if h in sys.argv:
            print help
            raise SystemExit, 1

    possible_args = [ak.strip().split()[-1] for ak in help.split('::')[:-1]]
    for a in sys.argv[1:]:
        aa = a.split('=')
        if len(aa)<2:
            if a in possible_args:
                sys.argv.remove( a)
                if a.startswith('no_'):
                    a = a[3:]
                    v = False
                else: v = True
                setattr( config, a, v)
                continue
        else:
            k = aa[0]
            if k+'=' in possible_args:
                vals = aa[1].split(',')
                setattr( config, k, vals)
                continue
        print '!ignoring arg', a


def report( config, ok_cases, fail_cases, fails, fmt, prn =(), header ='' ):
    from sa_generator import Printer
    all = len(ok_cases)+fails
    print 'config:', config
    print '============ ok:'
    print '\n'.join( fmt % a for a in ok_cases)
    print '---------- fail:', fails, 'of total', all, ';',(100*fails)/all,'%'
    print '\n'.join( (fmt % a) +' :::  '+e.replace('\n', config.one_line and '; ' or '\n\t') for a,e in fail_cases)
    if fails: print '---------- fail:', fails, 'of total', all, ';',(100*fails)/all,'%'
    print 'config:', config
    if config.generate:
        if not prn: print 'nothing to generate'
        else:
            if 'many' in config.generate:
                i = 0
                prnname = config.prnname
                print 'creating many', prnname
                for p in prn:
                    fname = Printer.testcasedef2name( p.split('\n',1)[0], config.funcname )
                    fname = prnname % (fname,)
                    #fname = prnname % ( fname+'%03s' % i ,)
                    file( fname, 'w').write( Printer._head + header + Printer.classdef + p + Printer.tail )
            else:    #_one:
                prnname = config.prnname % ('all',)
                print 'creating', prnname
                file( prnname,'w').write( Printer._head + header + Printer.classdef + '\n'.join(prn) + Printer.tail )


#####################

def always_lazy( klas, link, bases):
    if not klas or not link: return True
    klas=klas[0]
    link=link[0]
    if klas == link: return True  #self-ref
    if klas in bases[ link] or link in bases[ klas]: return True  #inh-self-ref
    return False
def lazyies( klas, link, bases):
    return always_lazy( klas,link,bases) and [True] or [True,False]


help_combination = '''\
combination options:
  no_sisters  :: only link to A,B,C themselves; no additional instances (A1,B1,C1)
  poly_all    :: do non-polymorphic even for inherit (default bool(poly)==bool(inherit)
  inhs=       :: which inheritance-kinds to use, e.g. concrete (default:all=None,concrete,tableinh)
  links=      :: all links to which types, e.g. =A,C  (default:all=None,A,B,C); uses C only if enabled (doC)
  Alinks=     :: A links to which types, e.g. =A,C    (default:=links)
  Blinks=     :: B links to which types, e.g. =A,None (default:=links)
'''

help_eager = '''\
  eager       :: also do eager/non-lazy references (default: no, only lazy)
'''
help_no_eager = '''\
  no_eager    :: don't do eagers, i.e. only lazy references (default: do lazy and eager if possible)
'''


class ConfigCombinator( Config):
    poly_all = False
    sisters = True
    eager = False

    inhs = [ None, 'concrete', 'tableinh']  #all valid ones
    #Binhs = [ '', 'A']         #all valid ones
    #Cinhs = Binhs + [ 'B']     #all valid ones

    links = ['',] #'A','B','C']    #all valid ones; [0] is nolink
    #Alinks = Blinks = Clinks = None #=use .links

    nolink = property( lambda me: me.__class__.links[0] )

    _inhs_validator = {
        'concrete': 'concrete', 'conc': 'concrete',
        'tableinh': 'tableinh', 'tabl': 'tableinh',
        '':None, None:None, 'None':None,
    }


    def inhpolycomb( config):
        inhs = config.get_inhs()
        polys = config.get_polys()
        for inh in inhs:
            for poly in (inh and polys or [0]):     #no inh->no poly
                yield inh,poly

    def linklazycomb( config, klas, links, bases):
        for link in links:
            for lazy in (config.eager and lazyies( klas, link, bases) or [True]):
                yield link,lazy

    def __init__( config):
        #TODO: remake it with sets
        nolink = config.nolink
        dvalidlink = dict.fromkeys( ['None', None, ''], nolink )
        for i in config.__class__.links[1:]:
            dvalidlink[i]=i
            j = i+'0'
            dvalidlink[j]=j
            j = i+'1'
            dvalidlink[j]=j
        config._links_validator = dvalidlink

    def getXlinks( config, X, ignores =[]):
        ll = getattr( config, X+'links') or config.links or ['']
        ll = [config._links_validator[v] for v in ll] #assert all valid
        if ignores:
            ll = [a for a in ll if not a or a[0] not in ignores]
        if config.sisters:  #B0,B1- means just B0/B1; B means B+B1 eventualy
            ll += [ k+'1' for k in ll if k
                                        and '1' not in k
                                        and '0' not in k
                                        and k+'1' not in ll
                    ]
        ll = [ k and k[-1]=='0' and k[0] or k  for k in ll ] #B0->B
        return ll

    def get_polys( config):
        return config.poly_all and [0,1] or [1]
    def get_inhs( config):
        return [ config._inhs_validator[k] for k in config.inhs]
    def getXinhs( config, X):
        name = X+'inhs'
        return [ k for k in getattr( config, name)
                    if k in getattr( config.__class__, name) ]


# vim:ts=4:sw=4:expandtab
