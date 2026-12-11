# LinguaDaily Taiwan Time Utilities

from datetime import datetime
from zoneinfo import ZoneInfo

TAIPEI_TZ = ZoneInfo("Asia/Taipei")


def taipei_now():
    return datetime.now(TAIPEI_TZ)


def taipei_today():
    return taipei_now().date()


if __name__ == "__main__":

    from datetime import timezone, timedelta

    now = taipei_now()

    assert now.utcoffset() == timedelta(hours=8)

    assert taipei_today() == now.date()

    utc = now.astimezone(timezone.utc)

    assert utc.astimezone(TAIPEI_TZ) == now

    print("[PASS] Taiwan timezone")
    print("[PASS] Taiwan date")
    print("[PASS] UTC conversion")
    print("Taipei:", now.isoformat())
