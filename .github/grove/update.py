"""Refresh the public activity panel. Run with the repository's GitHub Actions token."""

from calendar import month_name
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
import json
import os
import re
import subprocess
from artwork import ROOT, BADGES, BADGES_EN, shelf, forest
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
    if today < start + timedelta(days=7):
        days.update(
            calendar(login, start - timedelta(days=7), start - timedelta(days=1))
        )
    if not all(
        start + timedelta(days=i) in days
        for i in range((min(end, today) - start).days + 1)
    ):
        raise ValueError("Incomplete calendar, preserving previous artwork")
    return days


def repositories(login):
    pages = api(
        "--paginate",
        "--slurp",
        f"users/{login}/repos?type=owner&sort=pushed&per_page=100",
    )
    return [
        r
        for page in pages
        for r in page
        if not r["private"] and r["owner"]["login"].lower() == login.lower()
    ]


def late(timestamp):
    local = datetime.fromisoformat(timestamp.replace("Z", "+00:00")).astimezone(
        forest.BEIJING
    )
    return local.hour >= 23 or local.hour < 5


def has_night_commit(login, repos):
    for repo in repos:
        if not repo["size"]:
            continue
        commits = api(f"repos/{repo['full_name']}/commits?author={login}&per_page=100")
        if any(late(c["commit"]["author"]["date"]) for c in commits):
            return True
    return False


def metrics(days, year):
    monthly = [0] * 12
    previous = None
    run = longest = 0
    for day, n in sorted(days.items()):
        if day.year == year:
            monthly[day.month - 1] += n
        if n > 0:
            run = run + 1 if previous and day - previous == timedelta(days=1) else 1
            longest = max(longest, run)
            previous = day
    return monthly, longest


def unlock(existing, repos, night, cat, monthly, streak):
    flags = {
        "first": bool(repos),
        "moon": night,
        "cat": cat,
        "star": any(r["stargazers_count"] > 0 for r in repos),
        "week": streak >= 7,
        "hundred": sum(monthly) >= 100,
    }
    assert flags.keys() == BADGES.keys()
    return [k for k in BADGES if k in existing or flags[k]]


def publish(login, year, days):
    monthly, streak = metrics(days, year)
    path = ROOT / "README.md"
    md = path.read_text()
    state = DEST / "unlocked.json"
    previous = json.loads(state.read_text()) if state.exists() else []
    if not isinstance(previous, list) or set(previous) - BADGES.keys():
        raise ValueError("Invalid achievement history")
    repos = repositories(login)
    if not repos:
        raise ValueError("No public repositories returned")
    night = "moon" in previous or has_night_commit(login, repos)
    cat = "喂黑猫一条小鱼干" in md and (ROOT / "assets/treat/day.svg").is_file()
    earned = unlock(previous, repos, night, cat, monthly, streak)
    state.write_text(json.dumps(earned) + "\n")

    for mobile in (False, True):
        size = "-sm" if mobile else ""
        trees.draw(monthly, year, DEST / f"forest{size}.gif", mobile)
    for en in (False, True):
        render_panel(earned, year, monthly, en)


def render_panel(earned, year, monthly, en):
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
            shelf(
                DEST / f"{prefix}{theme}{size}.svg",
                earned,
                year,
                sum(monthly),
                theme == "night",
                mobile,
                en,
            )
    if en:
        names = ", ".join(BADGES_EN[k][0] for k in earned)
        months = ", ".join(
            f"{month_name[i]} ({count})" for i, count in enumerate(monthly, 1) if count
        )
        forest_alt = f"{sum(monthly)} contributions in {year}. " + months
        badges = f"Pixel achievements unlocked {len(earned)} / 6. {names}. Contribution Forest"
    else:
        names = "、".join(BADGES[k][0] for k in earned)
        months = "，".join(
            f"{i}月 {count} 次" for i, count in enumerate(monthly, 1) if count
        )
        forest_alt = f"{year} 年共 {sum(monthly)} 次贡献。" + months
        badges = f"像素成就已解锁 {len(earned)} / 6。{names}。贡献森林"
    block = f"""<!-- grove -->
<picture>
  <source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="{url("night-sm.svg")}">
  <source media="(max-width: 767px)" srcset="{url("day-sm.svg")}">
  <source media="(prefers-color-scheme: dark)" srcset="{url("night.svg")}">
  <img width="100%" src="{url("day.svg")}" alt="{badges}">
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
    print(forest_alt, "·", names)


if __name__ == "__main__":
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise SystemExit("Use the Grove workflow with its repository-scoped token.")
    login = os.environ["GITHUB_REPOSITORY_OWNER"]
    year = datetime.now(forest.BEIJING).year
    publish(login, year, read_calendar(login, year))
