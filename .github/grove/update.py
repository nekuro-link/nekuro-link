"""Refresh the public activity panel. Run with the repository's GitHub Actions token."""

from calendar import month_name
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
import json
import os
import re
import subprocess
from artwork import ROOT, forest_heading, forest
import trees

DEST = ROOT / "assets/grove"
QUERY = """query Calendar($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login:$login) {
    contributionsCollection(from:$from, to:$to) {
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
  }
}"""


def api(*args):
    result = subprocess.check_output(["gh", "api", *args], text=True, timeout=70)
    return json.loads(result)


def calendar(login, start, end):
    data = api(
        "graphql",
        "-f",
        "query=" + QUERY,
        "-f",
        "login=" + login,
        "-f",
        f"from={start}T00:00:00Z",
        "-f",
        f"to={end}T23:59:59Z",
    )
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = {
        date.fromisoformat(d["date"]): d["contributionCount"]
        for w in cal["weeks"]
        for d in w["contributionDays"]
    }
    if sum(days.values()) != cal["totalContributions"] or any(
        type(v) is not int or v < 0 for v in days.values()
    ):
        raise ValueError("Invalid GitHub calendar totals")
    return days


def read_calendar(login, year):
    start = date(year, 1, 1)
    end = date(year, 12, 31)
    # The first hours of a Beijing New Year can still fall on Dec 31 in UTC.
    today = datetime.now(timezone.utc).date()
    days = calendar(login, start, min(today, end)) if today >= start else {}
    if not all(
        start + timedelta(days=i) in days
        for i in range((min(end, today) - start).days + 1)
    ):
        raise ValueError("Incomplete calendar, preserving previous artwork")
    return days


def monthly_counts(days, year):
    monthly = [0] * 12
    for day, count in days.items():
        if day.year == year:
            monthly[day.month - 1] += count
    return monthly


def publish(year, days):
    monthly = monthly_counts(days, year)
    for mobile in (False, True):
        size = "-sm" if mobile else ""
        trees.draw(monthly, year, DEST / f"forest{size}.gif", mobile)
    for en in (False, True):
        render_panel(year, monthly, en)


def render_panel(year, monthly, en):
    path = ROOT / ("README.en.md" if en else "README.md")
    md = path.read_text()
    prefix = "en-" if en else ""

    def url(name):
        if name.endswith(".svg"):
            name = prefix + name
        version = sha256((DEST / name).read_bytes()).hexdigest()[:12]
        return f"assets/grove/{name}?v={version}"

    for mobile in (False, True):
        size = "-sm" if mobile else ""
        for theme in ("day", "night"):
            forest_heading(
                DEST / f"{prefix}{theme}{size}.svg",
                year,
                sum(monthly),
                theme == "night",
                mobile,
                en,
            )
    if en:
        months = ", ".join(
            f"{month_name[i]} ({count})" for i, count in enumerate(monthly, 1) if count
        )
        unit = "contribution" if sum(monthly) == 1 else "contributions"
        forest_alt = f"{sum(monthly)} {unit} in {year}. {months}".rstrip()
    else:
        months = "，".join(
            f"{i}月 {count} 次" for i, count in enumerate(monthly, 1) if count
        )
        forest_alt = f"{year} 年共 {sum(monthly)} 次贡献。" + months
    heading = "Contribution Forest" if en else "贡献森林"
    block = f"""<!-- grove -->
<picture>
  <source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="{url("night-sm.svg")}">
  <source media="(max-width: 767px)" srcset="{url("day-sm.svg")}">
  <source media="(prefers-color-scheme: dark)" srcset="{url("night.svg")}">
  <img width="100%" src="{url("day.svg")}" alt="{heading}">
</picture>
<picture>
  <source media="(max-width: 767px)" srcset="{url("forest-sm.gif")}">
  <img width="100%" src="{url("forest.gif")}" alt="{forest_alt}">
</picture>
<!-- /grove -->"""
    new, n = re.subn(
        "<!-- grove -->.*?<!-- /grove -->", lambda _: block, md, flags=re.S
    )
    if n != 1:
        raise ValueError("Expected one marked activity panel")
    path.write_text(new)
    print(forest_alt)


if __name__ == "__main__":
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise SystemExit("Use the Grove workflow with its repository-scoped token.")
    login = os.environ["GITHUB_REPOSITORY_OWNER"]
    year = datetime.now(forest.BEIJING).year
    publish(year, read_calendar(login, year))
