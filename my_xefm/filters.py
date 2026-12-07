import time


def modified_within(days):
    return lambda entry: entry.mtime >= time.time() - days * 24 * 3600


TODAY = {"label": "Modified today", "match": modified_within(1)}
YESTERDAY = {"label": "Modified within 2 days", "match": modified_within(2)}
