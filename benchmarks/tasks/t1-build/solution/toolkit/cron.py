"""Cron schedule evaluation."""

from datetime import datetime, timedelta


def next_run(expr: str, after: datetime) -> datetime:
    """Return the next time a cron schedule fires, strictly after `after`.

    expr is a 5-field cron expression. Fields are separated by one or more
    spaces, in this order:
        minute (0-59)   hour (0-23)   day-of-month (1-31)   month (1-12)
        day-of-week (0-6)
    Day-of-week 0 is Sunday and 6 is Saturday. 7 is not allowed.

    Each field is a comma-separated list of one or more items. An item is one of:
      "*"       every value in the field's range
      "n"       the single value n
      "a-b"     every value from a to b inclusive (a <= b)
      "*/k"     every k-th value of the whole range, starting at the range
                minimum (so "*/15" in the minute field means 0, 15, 30, 45)
      "a-b/k"   every k-th value from a to b (so "1-10/3" means 1, 4, 7, 10)
    k must be an integer of at least 1. Numbers are written with ASCII digits.
    Any other syntax raises ValueError: names such as "MON", a step without
    "*" or a range such as "5/15", and empty items such as "1,,2" or a trailing
    comma. So does any value outside its field's range, or a wrong number of
    fields.

    Day matching: the day-of-month field and the day-of-week field are each
    unrestricted only when the field text is exactly "*". Any other text,
    including "*/2", counts as restricted.
    - If both are unrestricted, every day matches.
    - If only one is restricted, that field alone decides whether a day matches.
    - If both are restricted, a day matches if EITHER its day-of-month OR its
      day-of-week matches.
    The minute, hour and month fields must always match.

    The result is the earliest matching minute strictly after `after`. Seconds
    and microseconds of `after` are ignored, so both 10:00:30 and 10:00:00 give
    10:01 as the next run of "* * * * *" (for 10:00:00 that is 10:01, not
    10:00). The result is a naive datetime. Month and year boundaries and leap
    days are handled, so "0 0 29 2 *" after 2025-03-01 gives 2028-02-29 00:00.

    `after` must be a naive datetime; a timezone-aware value raises ValueError.
    expr must be a str and after must be a datetime, otherwise TypeError is
    raised. If no matching minute exists within 9 years after `after` (for
    example day 31 of February in "0 0 31 2 *"), ValueError is raised.
    """
    if not isinstance(expr, str):
        raise TypeError("expr must be a str")
    if not isinstance(after, datetime):
        raise TypeError("after must be a datetime")
    if after.tzinfo is not None:
        raise ValueError("after must be a naive datetime")
    fields = expr.split()
    if len(fields) != 5:
        raise ValueError("expr must have exactly 5 fields")

    def number(text, lo, hi):
        if not text or any(ch not in "0123456789" for ch in text):
            raise ValueError("invalid number: %r" % (text,))
        value = int(text)
        if not lo <= value <= hi:
            raise ValueError("value %d is outside %d-%d" % (value, lo, hi))
        return value

    def parse_item(item, lo, hi):
        base, slash, step_text = item.partition("/")
        if slash:
            if not step_text or any(ch not in "0123456789" for ch in step_text):
                raise ValueError("invalid step: %r" % (item,))
            step = int(step_text)
            if step < 1:
                raise ValueError("step must be at least 1: %r" % (item,))
        else:
            step = 1
        if base == "*":
            first, last = lo, hi
        elif "-" in base:
            a_text, _, b_text = base.partition("-")
            first = number(a_text, lo, hi)
            last = number(b_text, lo, hi)
            if first > last:
                raise ValueError("range start is after its end: %r" % (item,))
        else:
            first = number(base, lo, hi)
            if slash:
                raise ValueError("a step needs '*' or a range: %r" % (item,))
            last = first
        return set(range(first, last + 1, step))

    field_sets = []
    for text, (lo, hi) in zip(fields, [(0, 59), (0, 23), (1, 31), (1, 12), (0, 6)]):
        values = set()
        for item in text.split(","):
            values.update(parse_item(item, lo, hi))
        field_sets.append(values)
    minutes, hours, days_of_month, months, days_of_week = field_sets
    dom_restricted = fields[2] != "*"
    dow_restricted = fields[4] != "*"

    start = after.replace(second=0, microsecond=0) + timedelta(minutes=1)
    day = start.replace(hour=0, minute=0)
    for _ in range(9 * 366 + 1):
        if day.month in months:
            dom_ok = day.day in days_of_month
            dow_ok = (day.weekday() + 1) % 7 in days_of_week
            if dom_restricted and dow_restricted:
                day_ok = dom_ok or dow_ok
            elif dom_restricted:
                day_ok = dom_ok
            elif dow_restricted:
                day_ok = dow_ok
            else:
                day_ok = True
            if day_ok:
                for hour in sorted(hours):
                    for minute in sorted(minutes):
                        candidate = day.replace(hour=hour, minute=minute)
                        if candidate >= start:
                            return candidate
        day += timedelta(days=1)
    raise ValueError("no matching time within 9 years after `after`")
