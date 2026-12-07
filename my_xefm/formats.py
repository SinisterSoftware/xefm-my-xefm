import datetime
import time


def age_format(value, entry):
    """Relative modified time: today / yesterday / N days (up to 28), else YYYY/MM/DD."""
    if not value:
        return ""
    if value > time.time():
        return time.strftime("%Y/%m/%d", time.localtime(value))
    now = time.time()
    days = (datetime.date.fromtimestamp(now) - datetime.date.fromtimestamp(value)).days
    if days == 0:
        return "today".rjust(10)
    if days == 1:
        return "yesterday".rjust(10)
    if days <= 28:
        return f"{days:>2} days".rjust(10)
    return time.strftime("%Y/%m/%d", time.localtime(value))


def size_format(value, entry):
    """Compact size; on pttimer:// the size is minutes * 1MB, shown as 2h30m."""
    if getattr(entry, "is_dir", False) and value is None:
        return "<DIR>"
    if value is None:
        return ""
    if str(entry.path).startswith("pttimer://"):
        m = round(value / (1024 * 1024))
        return f"{m // 60}h{m % 60:02d}m" if m >= 60 else f"{m}m"
    if value < 1024:
        return str(value)
    n = float(value)
    for unit in "KMGT":
        n /= 1024
        if n < 1024 or unit == "T":
            return f"{n:.1f}{unit}"
