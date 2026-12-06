import os, sys
from datetime import *
import json

def WeekStart(d):
    return d - timedelta(days = d.weekday())

def weekly_totals(values, result = {}):
    for Day in values:
        k = WeekStart(Day)
        if result.get(k) == None:
            result[k] = 0
        result[k] = result[k] + values[Day]
    return result

def best_week(values):
    totals = weekly_totals(values)
    if len(totals) == 0:
        return None
    best = None
    for k in totals:
        if best == None or totals[k] > totals[best]:
            best = k
    return best

def format_week(start, total, unit = ""):
    end = start + timedelta(days = 6)
    s = "%s - %s: %s" % (start.strftime("%b %d"), end.strftime("%b %d"), total)
    if unit != "":
        s = s + " " + unit
    return s
