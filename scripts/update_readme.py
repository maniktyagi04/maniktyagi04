"""Refreshes the auto-generated part of README.md and stats.json (stdlib only).

Blocks: <!--START_SECTION:name--> ... <!--END_SECTION:name-->
  contributions : the curated merged-PR table is preserved verbatim; any newer
                  merged PRs I shipped to repositories I do not own are appended
                  below it. Existing rows are never rewritten or duplicated.

stats.json keeps followers / public_repos / stars for the banner and tooling.
"""
import datetime
import json
import os
import pathlib
import re
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
STATS = ROOT / "stats.json"

DEFAULT_USER = "maniktyagi04"
MAX_ROWS = 15

# Repos whose merged PRs should never be auto-appended to the contributions table.
EXCLUDE_REPOS = {
    "lomesh2312/Intelligent-Property-Price-Prediction",
    "lomesh2312/Library_Lite",
}


def username():
    """GitHub login: PROFILE_USER, else the repo owner in Actions, else DEFAULT_USER."""
    for value in (os.environ.get("PROFILE_USER"), os.environ.get("GITHUB_REPOSITORY_OWNER"), DEFAULT_USER):
        value = (value or "").strip()
        if value and "<" not in value:
            return value
    return ""


# GITHUB_REPOSITORY_OWNER makes the workflow correct even if the repo is renamed.
USER = username()
SEARCH = (
    "https://api.github.com/search/issues?per_page=10&sort=created&order=desc&q="
    + urllib.parse.quote(f"is:pr is:merged author:{USER} -user:{USER}")
    if USER
    else ""
)


def get(url, as_json=False):
    headers = {"User-Agent": f"{USER}-profile-readme-updater", "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and "api.github.com" in url:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read()
    return json.loads(raw) if as_json else raw


def fmt(n):
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def escape_cell(text, limit=90):
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = text.replace("`", "'").replace("|", "\\|").replace("\n", " ").strip()
    return text if len(text) <= limit else text[: limit - 3].rstrip() + "..."


def row_key(text):
    return set(re.findall(r"github\.com/([\w.-]+/[\w.-]+)/pull/(\d+)", text))


def data_rows(block):
    """Table body rows of an existing block, excluding header and separator."""
    rows = []
    for line in block.strip().splitlines():
        line = line.strip()
        if line.startswith("|") and not set(line) <= set("|-: "):
            if not line.lower().startswith("| repository"):
                rows.append(line)
    return rows


def new_rows(existing):
    rows = []
    for item in get(SEARCH, True).get("items", []):
        full = "/".join(item["repository_url"].rstrip("/").split("/")[-2:])
        if full in EXCLUDE_REPOS:
            continue
        num = item["number"]
        if (full, str(num)) in existing:
            continue
        rows.append(
            f"| [**{full.split('/')[1]}**](https://github.com/{full}) "
            f"| `{escape_cell(item['title'])}` | [PR #{num}]({item['html_url']}) |"
        )
    return rows


def existing_keys(block):
    return set(re.findall(r"github\.com/([\w.-]+/[\w.-]+)/pull/(\d+)", block))


def contributions(text):
    pattern = re.compile(r"(<!--START_SECTION:contributions-->)(.*?)(<!--END_SECTION:contributions-->)", re.S)
    match = pattern.search(text)
    if not match:
        raise SystemExit("marker contributions missing")
    block = match.group(2)
    curated = data_rows(block)
    seen = existing_keys(block)

    fresh = []
    try:
        for row in new_rows(seen):
            fresh.append(row)
    except Exception as exc:  # offline / rate limited -> keep the curated table
        print(f"new merged PRs skipped: {exc}")

    rows = (curated + fresh)[:MAX_ROWS]
    body = "\n".join(
        ["| Repository | What I Changed | Merged PR |", "| :--- | :--- | :---: |"] + rows
    )
    return text[: match.start(2)] + "\n" + body + "\n" + text[match.end(2):]


def write_stats():
    user = get(f"https://api.github.com/users/{USER}", True)
    repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=updated", True)
    data = {
        "username": USER,
        "followers": user["followers"],
        "public_repos": user["public_repos"],
        "stars": sum(r.get("stargazers_count", 0) for r in repos),
        "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    STATS.write_text(json.dumps(data, indent=2) + "\n")
    print(
        f"stats: {data['followers']} followers · {data['public_repos']} repos · {fmt(data['stars'])} stars"
    )


if __name__ == "__main__":
    text = README.read_text()

    if not USER:
        print("no GitHub username resolved (set PROFILE_USER or DEFAULT_USER); skipping network refresh")
    else:
        try:
            write_stats()
        except Exception as exc:
            print(f"stats skipped, keeping previous values: {exc}")

        try:
            text = contributions(text)
        except SystemExit:
            raise
        except Exception as exc:
            print(f"contributions failed, keeping old block: {exc}")

    README.write_text(text)
    print("README updated")
