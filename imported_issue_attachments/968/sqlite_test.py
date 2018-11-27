import datetime
from sqlalchemy.databases.sqlite import StrfTime, DateTimeMixin

class TestStrfTime(object):
    strf = StrfTime()

    def test_post_1900(self):
        d = datetime.datetime(2008, 12, 15, 10, 15, 27, 450)
        out = self.strf.process(d)
        assert out == '2008-12-15 10:15:27.000450', out
        out2 = self.strf.legacy_process(d)
        assert out2 == '2008-12-15 10:15:27.450', out2

    def test_pre_1900(self):
        d = datetime.datetime(1890, 12, 15, 10, 15, 27, 450)
        out = self.strf.process(d)
        assert out == '1890-12-15 10:15:27.000450', out
        out2 = self.strf.legacy_process(d)
        assert out2 == '1890-12-15 10:15:27.450', out2

    def test_no_microseconds(self):
        d = datetime.datetime(1890, 12, 15, 10, 15, 27)
        out = self.strf.process(d)
        assert out == '1890-12-15 10:15:27.000000', out


class TestDateTimeMixin(object):
    def setUp(self):
        self.dtm = DateTimeMixin()
        self.dtm.__microsecond__ = True
        self.p = self.dtm.bind_processor(None)

    def test_post_1900(self):
        d = datetime.datetime(2008, 12, 15, 10, 15, 27, 450)
        out = self.p(d)
        # legacy is true by default
        assert out == '2008-12-15 10:15:27.450', out

    def test_pre_1900(self):
        d = datetime.datetime(1890, 12, 15, 10, 15, 27, 450)
        out = self.p(d)
        assert out == '1890-12-15 10:15:27.450', out2

    def test_no_microseconds(self):
        d = datetime.datetime(2008, 12, 15, 10, 15, 27)
        out = self.p(d)
        assert out == '2008-12-15 10:15:27.0', out

    def test_date(self):
        d = datetime.date(1990, 1, 1)
        out = self.p(d)
        assert out == '1990-01-01 00:00:00', out
        d = datetime.date(1890, 1, 1)
        out = self.p(d)
        assert out == '1890-01-01 00:00:00', out



