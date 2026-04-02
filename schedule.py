from datetime import date


PHASES = [
    (1, 7, 5),
    (8, 14, 15),
    (15, 21, 30),
    (22, 30, 50),
]

TIPS = {
    range(1, 4): "You're just getting started. Consistency matters more than volume right now.",
    range(4, 8): "Great start. Keep running daily — gaps hurt reputation more than low volume.",
    range(8, 15): "Entering phase 2 — volume increases. Make sure your seed list has at least 10 addresses.",
    range(15, 22): "Phase 3. You're building real momentum. Stay consistent.",
    range(22, 30): "Final phase. You're almost warmed. Avoid sending bulk campaigns until day 30.",
    range(30, 31): "Day 30 complete! This account is ready for full-volume sending.",
}


def day_number(init_date: date, today: date) -> int:
    return (today - init_date).days + 1


def emails_for_day(day: int) -> int:
    for start, end, count in PHASES:
        if start <= day <= end:
            return count
    return 0


def account_status(init_date: date, log: dict, today: date) -> str:
    day = day_number(init_date, today)
    if day > 30:
        return "warmed"
    if not log:
        return "not started"
    last_date = date.fromisoformat(max(log.keys()))
    if (today - last_date).days > 1:
        return "behind"
    return "warming"


def already_sent_today(log: dict, today: date) -> bool:
    return today.isoformat() in log


def tip_for_day(day: int) -> str:
    for day_range, tip in TIPS.items():
        if day in day_range:
            return tip
    return "Keep going — every day counts."
