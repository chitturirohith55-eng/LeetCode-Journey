from pathlib import Path
from datetime import date, timedelta
import re

root = Path(__file__).resolve().parent.parent
readme = root / "README.md"

problems = []
dates = set()
count = {"Easy": 0, "Medium": 0, "Hard": 0}


def get_details(code, key):
    for line in code.splitlines():
        if line.startswith("// " + key + ":"):
            return line.split(":", 1)[1].strip()
    return "Unknown"


for file in root.glob("20??/*/*.cpp"):
    match = re.fullmatch(r"(\d{2})-LC-(\d+)\.cpp", file.name)

    if not match:
        continue

    day, number = match.groups()
    month = int(file.parent.name[:2])
    year = int(file.parent.parent.name)

    solved = date(year, month, int(day))
    code = file.read_text(encoding="utf-8-sig")

    name = get_details(code, "Problem")
    level = get_details(code, "Difficulty").title()
    topic = get_details(code, "Topic")

    if level in count:
        count[level] += 1

    dates.add(solved)

    path = file.relative_to(root).as_posix()
    problems.append((solved, int(number), name, level, topic, path))


# Calculate streaks
streak = 0
longest = 0
previous = None

for day in sorted(dates):
    if previous and day - previous == timedelta(days=1):
        streak += 1
    else:
        streak = 1

    longest = max(longest, streak)
    previous = day

if previous and (date.today() - previous).days > 1:
    streak = 0

days = sum(day.year == 2027 for day in dates)


# Generate progress table
content = f"""
## Progress

| Difficulty | Solved |
|------------|--------|
| Easy | {count['Easy']} |
| Medium | {count['Medium']} |
| Hard | {count['Hard']} |
| **Total** | **{len(problems)}** |

- Days completed in 2027: {days}/365
- Current streak: {streak} days
- Longest streak: {longest} days

"""

last_month = None

for solved, number, name, level, topic, path in sorted(problems):
    month = solved.strftime("%B %Y")

    if month != last_month:
        content += f"\n## {month}\n\n"
        content += "| Date | Problem | Difficulty | Topic | Solution |\n"
        content += "|------|---------|------------|-------|----------|\n"
        last_month = month

    content += (
        f"| {solved:%d %b} | {number}. {name} | "
        f"{level} | {topic} | [C++]({path}) |\n"
    )


# Update README
start = "<!-- AUTO-START -->"
end = "<!-- AUTO-END -->"

text = readme.read_text(encoding="utf-8")

if start in text and end in text:
    before, remaining = text.split(start, 1)
    _, after = remaining.split(end, 1)
    text = before + start + "\n" + content + "\n" + end + after
elif start not in text and end not in text:
    text += f"\n\n{start}\n{content}\n{end}\n"
else:
    raise ValueError("Missing README marker")

readme.write_text(text, encoding="utf-8")

print("README updated.")