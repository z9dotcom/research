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
    raise NotImplementedError
