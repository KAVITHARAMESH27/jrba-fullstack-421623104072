from datetime import date
from math import floor

OPEN_HOUR = 6
CLOSE_HOUR = 22
MAX_HOURS = 3
PEAK_FROM = 18
PEAK_MULTIPLIER = 1.25
WEEKEND_EXTRA = 100
GST_PERCENT = 18

def is_peak(hour):
    return hour >= PEAK_FROM

def check_slot(start_hour, hours):
    if type(start_hour) is not int or type(hours) is not int:
        return "Start hour and hours must be numbers."
    if not OPEN_HOUR <= start_hour < CLOSE_HOUR:
        return "Start hour must be between 6 and 21."
    if not 1 <= hours <= MAX_HOURS:
        return "Hours must be between 1 and 3."
    if start_hour + hours > CLOSE_HOUR:
        return "Booking must finish by 22:00."
    return None

def quote(price_per_hour, play_date, start_hour, hours):
    error = check_slot(start_hour, hours)
    if error:
        raise ValueError(error)
    day = date.fromisoformat(play_date)
    lines = []
    subtotal = 0
    for hour in range(start_hour, start_hour + hours):
        rate = price_per_hour * (PEAK_MULTIPLIER if is_peak(hour) else 1)
        if day.weekday() >= 5:
            rate += WEEKEND_EXTRA
        rate = int(rate)
        lines.append({"hour": hour, "rate": rate})
        subtotal += rate
    gst = int((subtotal * GST_PERCENT + 50) // 100)
    return {"lines": lines, "subtotal": subtotal, "gst": gst, "total": subtotal + gst}
