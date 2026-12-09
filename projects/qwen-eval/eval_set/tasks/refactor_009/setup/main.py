import datetime


def parse_date(s):
    y, m, d = s.split('-')
    return datetime.date(int(y), int(m), int(d))


def year_of(s):
    return parse_date(s).year
