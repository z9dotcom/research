"""Interval merging and coverage."""


def merge(intervals) -> list:
    """Merge overlapping and touching intervals.

    intervals is any iterable of 2-item sequences (tuples or lists) written
    [start, end] with start <= end. An element that does not have exactly two
    items, or whose start is greater than its end, raises ValueError. An empty
    iterable gives [].

    Returns a new list of (start, end) tuples sorted by start. Overlapping
    intervals are combined, and so are touching intervals: [1, 3] and [3, 5]
    become (1, 5), and [1, 4] and [2, 3] become (1, 4). Disjoint intervals
    such as [1, 2] and [3, 4] stay separate. A zero-length interval such as
    [2, 2] is kept as (2, 2) unless it overlaps or touches another interval.
    The input is not modified.
    """
    pairs = []
    for item in intervals:
        try:
            start, end = item
        except (TypeError, ValueError):
            raise ValueError("each interval must be a (start, end) pair") from None
        if start > end:
            raise ValueError("interval start must not be greater than its end")
        pairs.append((start, end))
    pairs.sort()
    result = []
    for start, end in pairs:
        if result and start <= result[-1][1]:
            prev_start, prev_end = result[-1]
            result[-1] = (prev_start, max(prev_end, end))
        else:
            result.append((start, end))
    return result


def insert(intervals, new) -> list:
    """Add one interval to a collection and return the merged result.

    intervals is any iterable of 2-item sequences and new is one 2-item
    sequence. The result is equivalent to merge(list(intervals) + [new]), so
    the same validation (ValueError) and the same output format (a sorted list
    of (start, end) tuples) apply. For example insert([(1, 2), (5, 6)], (2, 5))
    gives [(1, 6)]. The input is not modified.
    """
    return merge(list(intervals) + [new])


def total_covered(intervals):
    """Return the total length covered by the union of the intervals.

    The length of an interval is end - start. Overlapping parts are counted
    once, while touching intervals add up: [1, 3] and [3, 5] cover 4. The same
    validation as merge applies (ValueError). Empty input gives 0. The result is
    a number, and an int when all the endpoints are ints.
    """
    return sum(end - start for start, end in merge(intervals))
