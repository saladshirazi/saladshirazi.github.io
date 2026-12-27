import os
import re
import json
import urllib.request
from pathlib import Path

HTML_FILE = Path("index.html")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

REPOS = [
    {
        "repo": "GFW-knocker/MahsaNG",
        "href_pattern": r"https://github\.com/GFW-knocker/MahsaNG/releases/download/[^\"']+",
        "asset_prefer": ["universal.apk", ".apk"],
    },
    {
        "repo": "getlantern/lantern",
        "href_pattern": r"https://github\.com/getlantern/lantern/releases/download/[^\"']+",
        "asset_prefer": ["lantern-installer-beta.apk", ".apk"],
    },
    {
        "repo": "UnboundTechCo/defyxVPN",
        "href_pattern": r"https://github\.com/UnboundTechCo/defyxVPN/releases/download/[^\"']+",
        "asset_prefer": ["universal.apk", ".apk"],
    },
    {
        "repo": "shirokhorshid/shirokhorshid-android",
        "href_pattern": r"https://github\.com/shirokhorshid/shirokhorshid-android/releases/download/[^\"']+",
        "asset_prefer": [".apk"],
    },
    {
        "repo": "patterniha/PattNG",
        "href_pattern": r"https://github\.com/patterniha/PattNG/releases/download/[^\"']+",
        "asset_prefer": ["universal.apk", ".apk"],
    },
]


def fetch_latest_release(repo: str) -> dict | None:
    url = f"https://api.github.com/repos/{repo}/releases/latest"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "html-release-updater",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"[WARN] Failed to fetch {repo}: {e}")
        return None


def pick_asset_url(release: dict, prefer_list: list[str]) -> str | None:
    assets = release.get("assets", [])
    for pref in prefer_list:
        p = pref.lower()
        for asset in assets:
            name = asset.get("name", "").lower()
            if name.endswith(p) or p in name:
                return asset.get("browser_download_url")
    return None


def main() -> None:
    if not HTML_FILE.exists():
        raise FileNotFoundError(f"{HTML_FILE} not found.")

    html = HTML_FILE.read_text(encoding="utf-8")
    updated = html

    for item in REPOS:
        repo = item["repo"]
        release = fetch_latest_release(repo)
        if not release:
            continue

        new_url = pick_asset_url(release, item["asset_prefer"])
        if not new_url:
            print(f"[WARN] No matching asset found for {repo}")
            continue

        new_html, count = re.subn(item["href_pattern"], new_url, updated)
        if count > 0 and new_html != updated:
            print(f"[OK] {repo}: updated {count} link(s) -> {new_url}")
            updated = new_html
        else:
            print(f"[SKIP] {repo}: already up-to-date or pattern not matched.")

    if updated != html:
        HTML_FILE.write_text(updated, encoding="utf-8")
        print("index.html updated successfully.")
    else:
        print("No URL changes needed.")


if __name__ == "__main__":
    main()
