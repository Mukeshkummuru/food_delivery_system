from datetime import datetime

def minutes_between(start, end):
    return int((end - start).total_seconds() / 60)
