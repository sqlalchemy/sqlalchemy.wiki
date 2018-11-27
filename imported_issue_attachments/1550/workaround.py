import sqlalchemy.util
mp = sqlalchemy.util.monkeypatch_proxied_specials
def monkeypatch_proxied_specials(into_cls, from_cls, skip=None, only=None,
                                 name='self.proxy', from_instance=None):
    into_cls.get_history = lambda s, i: (False, True, False)
    mp(into_cls, from_cls, skip, only, name, from_instance)
sqlalchemy.util.monkeypatch_proxied_specials = monkeypatch_proxied_specials
