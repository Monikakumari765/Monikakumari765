"""Refresh the profile card from the public GitHub calendar, in calendar order."""
from datetime import datetime, timedelta
from pathlib import Path
import re
from subprocess import check_output
from zoneinfo import ZoneInfo


def calendar(html, today):
    start = today.replace(month=1, day=1)
    days = dict(re.findall(r'data-date="([0-9-]+)" id="(contribution-day-component-[^"]+)"', html))
    counts = dict(re.findall(
        r'for="(contribution-day-component-[^"]+)"[^>]*>\s*(No|[0-9,]+) contributions? on', html))
    values = {}
    for i in range((today - start).days + 1):
        day = start + timedelta(days=i)
        count = counts[days[day.isoformat()]]
        values[day] = 0 if count == "No" else int(count.replace(",", ""))
    heading = re.search(r'([0-9,]+)\s+contributions?\s+in\s+' + str(today.year), html)
    if not heading or sum(values.values()) != int(heading[1].replace(",", "")):
        raise ValueError("Incomplete calendar or inconsistent yearly total")
    return values


def period(end, length):
    if not length:
        return "No streak"
    start = end - timedelta(days=length - 1)
    label = lambda day: f"{day:%b} {day.day}"
    return label(start) if length == 1 else f"{label(start)} - {label(end)}"


def render(values):
    today = max(values)
    current = longest = 0
    last = best = today
    for day, count in sorted(values.items()):
        if count:
            current += 1
            last = day
            if current > longest:
                longest, best = current, day
        elif day != today:
            current = 0
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="495" height="195" viewBox="0 0 495 195" role="img">
  <title>{today.year} contributions: {sum(values.values())}. Current streak: {current}. Longest streak: {longest}.</title>
  <rect width="495" height="195" rx="5" fill="#1A1B27"/>
  <path d="M165 28V170 M330 28V170" stroke="#E4E2E2"/>
  <circle cx="247.5" cy="71" r="40" stroke="#70A5FD" stroke-width="5" fill="none"/>
  <ellipse cx="247.5" cy="32" rx="13" ry="18" fill="#1A1B27"/>
  <path fill="#70A5FD" d="M249 20c0 6 1 9-3 9-2 0-3-2-3-4-4 4-6 7-5 11 2 8 16 9 19-1 1-6-4-12-8-15z"/>
  <path fill="#1A1B27" d="M252 29c0 5-9 1-9 7 0 6 14 5 9-7z"/>
  <g text-anchor="middle" font-family="Segoe UI, Ubuntu, sans-serif" fill="#70A5FD">
    <g font-size="28" font-weight="700">
      <text x="82.5" y="80">{sum(values.values()):,}</text>
      <text x="247.5" y="80" fill="#BF91F3">{current}</text>
      <text x="412.5" y="80">{longest}</text>
    </g>
    <g font-size="14">
      <text x="82.5" y="116">Total Contributions</text>
      <text x="247.5" y="140" fill="#BF91F3" font-weight="700">Current Streak</text>
      <text x="412.5" y="116">Longest Streak</text>
    </g>
    <g font-size="12" fill="#38BDAE">
      <text x="82.5" y="146">Jan 1, {today.year} - Present</text>
      <text x="247.5" y="166">{period(last, current)}</text>
      <text x="412.5" y="146">{period(best, longest)}</text>
    </g>
  </g>
</svg>
"""


if __name__ == "__main__":
    today = datetime.now(ZoneInfo("Asia/Kolkata")).date()
    url = ("https://github.com/users/Monikakumari765/contributions"
           f"?from={today.year}-01-01&to={today}")
    html = check_output(["curl", "-fsSL", "--max-time", "30", "--retry", "2", url], text=True)
    values = calendar(html, today)
    Path("contributions.svg").write_text(render(values))
