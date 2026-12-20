import re

#test comment

def decode_time(time_str):
    times = {
        "day(s)": 86400,
        "d": 86400,
        "hour(s)": 3600,
        "h": 3600,
        "minute(s)": 60,
        "m": 60,
        "week(s)": 604800,
        "w": 604800,
        "second(s)": 1,
        "s": 1,
    }
    duration = 0

    #allow for multiple time units, e.g. "1 day 2 hours"
    for unit in times:
        pattern = r'(\d+)\s*' + unit + r'\b'
        match = re.search(pattern, time_str)
        if match:
            duration += int(match.group(1)) * times[unit]

    return duration

print(decode_time("10 minutes"))
