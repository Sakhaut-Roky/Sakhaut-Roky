import json
import os
import urllib.request
from datetime import datetime, timezone, timedelta

USERNAME = "Sakhaut-Roky"
BD_TZ = timezone(timedelta(hours=6))


def fetch_json(url: str, token: str | None = None):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-profile-sync",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    token = os.environ.get("GITHUB_TOKEN")
    now_utc = datetime.now(timezone.utc)
    now_bd = now_utc.astimezone(BD_TZ)

    user = fetch_json(f"https://api.github.com/users/{USERNAME}", token)
    repos = fetch_json(
        f"https://api.github.com/users/{USERNAME}/repos?sort=pushed&per_page=10&type=owner",
        token,
    )

    recent_public_repos = [
        {
            "name": r["name"],
            "language": r.get("language"),
            "pushed_at": r.get("pushed_at"),
            "stars": r.get("stargazers_count", 0),
        }
        for r in repos
        if not r.get("private") and r["name"] != USERNAME
    ][:6]

    snapshot = {
        "username": USERNAME,
        "synced_at_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "synced_at_bd": now_bd.strftime("%Y-%m-%d %I:%M %p (+06)"),
        "public_repos": user.get("public_repos", 0),
        "followers": user.get("followers", 0),
        "following": user.get("following", 0),
        "recent_public_repos": recent_public_repos,
    }

    os.makedirs("data", exist_ok=True)
    with open("data/profile-snapshot.json", "w", encoding="utf-8") as f:
        json.dump(snapshot, f, indent=2)
        f.write("\n")

    print(f"Synced profile snapshot at {snapshot['synced_at_bd']}")


if __name__ == "__main__":
    main()
