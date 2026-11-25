"""Public GitHub numbers through the GraphQL API (stdlib only)."""
import datetime as dt
import json
import os
import urllib.request
from collections import Counter

QUERY = """query($login:String!){user(login:$login){followers{totalCount}
contributionsCollection{totalCommitContributions totalPullRequestContributions
 contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount}}}}
repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){
 totalCount nodes{name description pushedAt primaryLanguage{name}
 languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""


def fetch(cfg):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN is not set (try: GITHUB_TOKEN=$(gh auth token) python -m gen)")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": cfg["login"]}}).encode(),
        {"Authorization": f"bearer {token}", "User-Agent": "profile-renderer"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(f"GitHub API error: {data['errors']}")
    u = data["data"]["user"]
    now = dt.datetime.now(dt.timezone.utc)

    langs, repos = Counter(), []
    for n in u["repositories"]["nodes"]:
        for e in n["languages"]["edges"]:
            if e["node"]["name"] not in cfg["skip_languages"]:
                langs[e["node"]["name"]] += e["size"]
        if n["name"] in cfg["skip_repos"]:
            continue
        pushed = dt.datetime.fromisoformat(n["pushedAt"].replace("Z", "+00:00"))
        repos.append({"name": n["name"], "days": max(0, (now - pushed).days),
                      "lang": (n["primaryLanguage"] or {}).get("name", "-"),
                      "text": cfg["blurbs"].get(n["name"]) or n["description"] or ""})
    total = sum(langs.values()) or 1
    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    return {"repos": repos, "repo_count": u["repositories"]["totalCount"],
            "followers": u["followers"]["totalCount"],
            "langs": [(k, v / total) for k, v in langs.most_common(6)],
            "weeks": [w["contributionDays"] for w in cal["weeks"]],
            "contribs": cal["totalContributions"], "commits": cc["totalCommitContributions"],
            "prs": cc["totalPullRequestContributions"], "best": best,
            "peak": max(days, key=lambda d: d["contributionCount"]),
            "generated": now.strftime("%Y-%m-%d %H:%M UTC")}
