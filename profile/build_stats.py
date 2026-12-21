"""Generate the activity cards (heatmap, totals, languages) from the GitHub GraphQL API.

Usage: GH_TOKEN=... GH_USER=... python profile/build_stats.py

Runs daily in .github/workflows/stats.yml with the workflow's own GITHUB_TOKEN.
Contribution counts include private contributions if the profile shows them.
Languages are averaged over public, non-fork repositories, so one huge repository
does not dominate. Any API error stops the script before a file is written, so the
last good cards stay in place.
"""
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timezone

from kit import GAP, blend, outline, save, text, animate

MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
LANG_LIMIT = 5
LANG_ACCENTS = ("river", "grass", "wheat", "dusk", "sunset")
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]

PROFILE = """query($login:String!){user(login:$login){
  createdAt
  repositories(ownerAffiliations:OWNER, privacy:PUBLIC){totalCount}
  contributionsCollection{contributionCalendar{totalContributions
    weeks{contributionDays{date weekday contributionCount contributionLevel}}}}}}"""

YEAR = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){
  contributionsCollection(from:$from,to:$to){contributionCalendar{totalContributions}}}}"""

LANGS = """query($login:String!,$cursor:String){user(login:$login){
  repositories(first:100, after:$cursor, ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false){
    pageInfo{hasNextPage endCursor}
    nodes{languages(first:20){edges{size node{name}}}}}}}"""


def gql(token, query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise RuntimeError(payload["errors"])
    return payload["data"]["user"]


def collect(token, login):
    user = gql(token, PROFILE, login=login)
    cal = user["contributionsCollection"]["contributionCalendar"]
    since = int(user["createdAt"][:4])

    total = 0
    for year in range(since, datetime.now(timezone.utc).year + 1):
        r = gql(token, YEAR, login=login, **{"from": f"{year}-01-01T00:00:00Z", "to": f"{year}-12-31T23:59:59Z"})
        total += r["contributionsCollection"]["contributionCalendar"]["totalContributions"]

    shares, counted, cursor = {}, 0, None
    while True:
        page = gql(token, LANGS, login=login, cursor=cursor)["repositories"]
        for repo in page["nodes"]:
            edges = repo["languages"]["edges"]
            if not edges:
                continue
            counted += 1
            size = sum(e["size"] for e in edges)
            for e in edges:
                shares[e["node"]["name"]] = shares.get(e["node"]["name"], 0) + e["size"] / size
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]

    top = sorted(shares.items(), key=lambda kv: -kv[1])[:LANG_LIMIT]
    return {
        "since": since,
        "total": total,
        "year": cal["totalContributions"],
        "repos": user["repositories"]["totalCount"],
        "weeks": cal["weeks"],
        "languages": [(name, share / counted) for name, share in top] if counted else [],
    }


def number(n):
    return f"{n:,}".replace(",", ".")


def streak(days):
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    return best


def totals(data):
    width, height = 412, 232
    days = [d for w in data["weeks"] for d in w["contributionDays"]]
    rows = [
        ("Contribuições, últimos 12 meses", number(data["year"])),
        (f"Contribuições desde {data['since']}", number(data["total"])),
        ("Dias ativos, últimos 12 meses", number(sum(1 for d in days if d["contributionCount"]))),
        ("Maior sequência, 12 meses", f"{streak(days)} dias"),
        ("Repositórios públicos", number(data["repos"])),
    ]

    def draw(t):
        body = [outline(width, height, t), text(24, 40, "Totais", 16, t["text"], weight=600)]
        for i, (label, value) in enumerate(rows):
            y = 76 + i * 32
            body += [text(24, y, label, 15, t["muted"]), text(width - 24, y, value, 15, t["text"], weight=600, anchor="end")]
        return "\n".join(body)

    save("stats-totais", width, height + GAP, "Totais. " + ". ".join(f"{l}: {v}" for l, v in rows), draw)


def languages(data):
    width, height = 412, 232
    bar_x, bar_w = 140, 184
    langs = data["languages"]
    top = langs[0][1] if langs else 1

    def draw(t):
        body = [outline(width, height, t), text(24, 40, "Linguagens", 16, t["text"], weight=600),
                text(width - 24, 40, "média por repo público", 13, t["muted"], anchor="end")]
        for i, (name, share) in enumerate(langs):
            y = 76 + i * 32
            body += [
                text(24, y, name, 15, t["muted"]),
                f'<rect x="{bar_x}" y="{y - 8}" width="{bar_w}" height="6" rx="3" fill="{t["track"]}"/>',
                f'<rect x="{bar_x}" y="{y - 8}" width="{max(6, bar_w * share / top):.1f}" height="6" rx="3" '
                f'fill="{t[LANG_ACCENTS[i]][0]}"/>',
                text(width - 24, y, f"{share * 100:.1f}%".replace(".", ","), 15, t["text"], weight=600, anchor="end"),
            ]
        return "\n".join(body)

    title = "Linguagens em repositórios públicos. " + ", ".join(f"{n} {s:.1%}" for n, s in langs)
    save("stats-linguagens", width, height + GAP, title, draw)


def heatmap(data):
    weeks = data["weeks"][-52:]
    cell, pitch, left, top = 12, 15, 24, 84
    width, height = 828, 208

    def draw(t):
        shades = [t["track"], *(blend(t["track"], t["grass"][0], a) for a in (.35, .58, .8, 1))]
        delays = "".join(f".w{i}{{animation-delay:{i * .045:.3f}s}}" for i in range(len(weeks)))
        body = [
            animate(".w{animation:wind 8s ease-in-out infinite}" + delays,
                    "@keyframes wind{0%,14%,100%{opacity:1;transform:none}7%{opacity:.55;transform:translateY(-3px)}}"),
            outline(width, height, t),
            text(24, 40, f"{number(data['year'])} contribuições nos últimos 12 meses", 16, t["text"], weight=600),
        ]
        month, last_label = None, -100
        for i, week in enumerate(weeks):
            x = left + i * pitch
            first = date.fromisoformat(week["contributionDays"][0]["date"])
            if first.month != month:
                if x - last_label >= 2 * pitch and i < len(weeks) - 2:
                    body.append(text(x, top - 12, MONTHS[first.month - 1], 14, t["muted"]))
                    last_label = x
                month = first.month
            body.append(f'<g class="w w{i}">')
            for d in week["contributionDays"]:
                body.append(f'<rect x="{x}" y="{top + d["weekday"] * pitch}" width="{cell}" height="{cell}" rx="2.5" '
                            f'fill="{shades[LEVELS.index(d["contributionLevel"])]}"/>')
            body.append("</g>")
        return "\n".join(body)

    save("stats-heatmap", width, height + GAP, f"{number(data['year'])} contribuições nos últimos 12 meses", draw)


if __name__ == "__main__":
    token, login = os.environ.get("GH_TOKEN"), os.environ.get("GH_USER")
    if not token or not login:
        sys.exit("GH_TOKEN and GH_USER are required")
    stats = collect(token, login)
    totals(stats)
    languages(stats)
    heatmap(stats)
    print({k: v for k, v in stats.items() if k != "weeks"})
