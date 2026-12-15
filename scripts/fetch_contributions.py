"""Grab my public contribution calendar from GitHub and save it as JSON.

GitHub serves the calendar as plain HTML at /users/<name>/contributions, the same
fragment the profile page uses, so no token or GraphQL is needed.
"""

import json
import os
import re
from collections import OrderedDict
from datetime import date, timedelta

import requests
from bs4 import BeautifulSoup

USER = os.environ.get("GH_USER", "Anirudh2002")
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "contributions.json")


def parse(html):
    soup = BeautifulSoup(html, "html.parser")

    # hover tooltips hold the actual counts, e.g. "3 contributions on May 2nd."
    counts = {}
    for tip in soup.find_all("tool-tip"):
        m = re.match(r"\s*(\d[\d,]*) contribution", tip.get_text())
        counts[tip.get("for")] = int(m.group(1).replace(",", "")) if m else 0

    days = []
    for td in soup.select("td.ContributionCalendar-day[data-date]"):
        days.append({
            "date": td["data-date"],
            "level": int(td.get("data-level", 0)),
            "count": counts.get(td.get("id"), 0),
        })
    days.sort(key=lambda d: d["date"])

    total = sum(d["count"] for d in days)
    heading = soup.find(string=re.compile(r"contributions?\s+in the last year"))
    if heading:
        m = re.search(r"(\d[\d,]*)", heading)
        if m:
            total = int(m.group(1).replace(",", ""))
    return days, total


def streaks(days):
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] > 0 else 0
        longest = max(longest, run)
    current = 0
    for d in reversed(days):
        if d["count"] > 0:
            current += 1
        elif current == 0 and d["date"] == date.today().isoformat():
            continue  # today isn't over yet, don't break the streak
        else:
            break
    return current, longest


def main():
    url = f"https://github.com/users/{USER}/contributions"
    resp = requests.get(url, headers={"User-Agent": f"{USER}-profile-bot"}, timeout=30)
    resp.raise_for_status()
    days, total = parse(resp.text)
    if not days:
        raise SystemExit("Couldn't find any days in the calendar, GitHub may have changed the HTML.")

    current, longest = streaks(days)
    best = max(days, key=lambda d: d["count"])
    monthly = OrderedDict()
    for d in days:
        monthly[d["date"][:7]] = monthly.get(d["date"][:7], 0) + d["count"]

    data = {
        "user": USER,
        "total": total,
        "current_streak": current,
        "longest_streak": longest,
        "best_day": best,
        "monthly": monthly,
        "days": days,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print(f"{len(days)} days, {total} contributions, streak {current} (best {longest})")


if __name__ == "__main__":
    main()
