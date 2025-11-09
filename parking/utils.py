from datetime import datetime, timedelta
import math

def compute_amount(started_at, ended_at, hourly_rate, free_minutes=15, daily_cap=25.0):
    # Free period
    duration = ended_at - started_at
    if duration.total_seconds() <= free_minutes * 60:
        return 0.0
    # chargeable minutes
    minutes = max(0, (duration.total_seconds()/60) - free_minutes)
    # prorated to the minute
    per_minute = hourly_rate / 60.0
    amount = minutes * per_minute
    # apply daily cap per 24h block
    days = math.ceil(duration.total_seconds() / (24*3600))
    cap = daily_cap * max(1, days)
    return round(min(amount, cap), 2)
