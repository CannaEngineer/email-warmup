from datetime import date
import schedule


def test_day_number():
    assert schedule.day_number(date(2026, 4, 2), date(2026, 4, 2)) == 1
    assert schedule.day_number(date(2026, 4, 2), date(2026, 4, 9)) == 8
    assert schedule.day_number(date(2026, 4, 2), date(2026, 5, 2)) == 31


def test_emails_for_day():
    assert schedule.emails_for_day(1) == 5
    assert schedule.emails_for_day(7) == 5
    assert schedule.emails_for_day(8) == 15
    assert schedule.emails_for_day(14) == 15
    assert schedule.emails_for_day(15) == 30
    assert schedule.emails_for_day(21) == 30
    assert schedule.emails_for_day(22) == 50
    assert schedule.emails_for_day(30) == 50
    assert schedule.emails_for_day(31) == 0  # past warmup


def test_account_status_warming():
    log = {"2026-04-02": 5}
    status = schedule.account_status(date(2026, 4, 2), log, today=date(2026, 4, 3))
    assert status == "warming"


def test_account_status_warmed():
    # init_date = April 2, today = May 3 => day 32, past warmup window
    log = {"2026-04-30": 50}
    status = schedule.account_status(date(2026, 4, 2), log, today=date(2026, 5, 3))
    assert status == "warmed"


def test_account_status_behind():
    log = {"2026-04-02": 5}
    # today is April 5, last send was April 2 — 2 days gap
    status = schedule.account_status(date(2026, 4, 2), log, today=date(2026, 4, 5))
    assert status == "behind"


def test_account_status_not_started():
    log = {}
    status = schedule.account_status(date(2026, 4, 2), log, today=date(2026, 4, 2))
    assert status == "not started"


def test_already_sent_today():
    log = {"2026-04-02": 5}
    assert schedule.already_sent_today(log, date(2026, 4, 2)) is True
    assert schedule.already_sent_today(log, date(2026, 4, 3)) is False


def test_tip_for_day():
    tip = schedule.tip_for_day(1)
    assert isinstance(tip, str) and len(tip) > 0
    tip30 = schedule.tip_for_day(30)
    assert "complete" in tip30.lower() or "ready" in tip30.lower()
