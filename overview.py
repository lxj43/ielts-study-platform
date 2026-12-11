"""Prepare the learning calendar and recent activity for the dashboard."""

from calendar import Calendar
from collections import Counter
from datetime import date, timedelta


def learning_overview(timestamps, review_activity, today, month_param='', day_param=''):
    learned = Counter(date.fromisoformat(timestamp[:10]) for timestamp in timestamps)
    reviewed = Counter(date.fromisoformat(day) for day, _ in review_activity)
    active = {day for day in learned.keys() | reviewed.keys() if day <= today}
    current_month = today.replace(day=1)
    try:
        month = min(date.fromisoformat(f'{month_param}-01'), current_month)
    except ValueError:
        month = current_month

    month_days = {day for day in active if day.replace(day=1) == month}
    default_day = today if month == current_month else max(month_days, default=month)
    try:
        selected = date.fromisoformat(day_param)
    except ValueError:
        selected = default_day
    if selected.replace(day=1) != month or selected > today:
        selected = default_day

    weeks = Calendar().monthdayscalendar(month.year, month.month)
    days = [[month.replace(day=n) if n else None for n in week] for week in weeks]
    previous_month = (month - timedelta(days=1)).replace(day=1) if month > date.min else None
    next_month = (month.replace(day=28) + timedelta(days=4)).replace(day=1) if month < current_month else None

    recent = [today - timedelta(days=offset) for offset in range(6, -1, -1)]
    streak_end = today if today in active else today - timedelta(days=1)
    streak = 0
    while streak_end in active:
        streak += 1
        streak_end -= timedelta(days=1)

    return {
        'today': today, 'month': month, 'previous_month': previous_month, 'next_month': next_month,
        'weeks': days, 'selected': selected, 'month_active': len(month_days),
        'learned': learned, 'reviewed': reviewed, 'recent': recent, 'streak': streak,
        'recent_learned': sum(learned[day] for day in recent), 'recent_reviewed': sum(reviewed[day] for day in recent),
        'peak': max(1, *(learned[day] + reviewed[day] for day in recent)),
    }
