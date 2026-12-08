import json
import re
import urllib.request

REPO = "itzzace/ytkace"
API_URL = f"https://api.github.com/repos/{REPO}/releases/latest"

req = urllib.request.Request(
    API_URL,
    headers={"User-Agent": "ytkace-sidestore-source"}
)
with urllib.request.urlopen(req) as resp:
    release = json.loads(resp.read().decode("utf-8"))

# Pick the official iOS 17+ IPA (excludes the iOS16 build)
ipa_asset = next(
    (
        a for a in release.get("assets", [])
        if a["name"].endswith(".ipa") and "iOS16" not in a["name"]
    ),
    None,
)

if not ipa_asset:
    raise RuntimeError("No iOS 17+ IPA asset found in latest release.")

# Extract the YouTube version (e.g. 21.49.5) so SideStore detects updates cleanly
match = re.search(r"YouTube_([0-9.]+)\.ipa$", ipa_asset["name"])
yt_version = match.group(1) if match else release["tag_name"].lstrip("v")
ytkace_version = release["tag_name"].lstrip("v")

source = {
    "name": "YTKACE (Official Direct)",
    "identifier": "com.custom.ytkace.direct",
    "subtitle": "Auto-synced from github.com/itzzace/ytkace",
    "description": "Pulls official YTKACE IPAs directly from GitHub Releases.",
    "iconURL": "https://raw.githubusercontent.com/itzzace/ytkace/main/Resources/YTKACE.bundle/icon.png",
    "tintColor": "FF0000",
    "website": f"https://github.com/{REPO}",
    "apps": [
        {
            "name": "YTKACE",
            "bundleIdentifier": "com.google.ios.youtube",
            "developerName": "itzzace",
            "subtitle": f"YTKACE {ytkace_version} · YouTube {yt_version}",
            "localizedDescription": release.get("body", "Official YTKACE release."),
            "iconURL": "https://raw.githubusercontent.com/itzzace/ytkace/main/Resources/YTKACE.bundle/icon.png",
            "tintColor": "FF0000",
            "version": yt_version,
            "versionDate": release["published_at"],
            "size": ipa_asset["size"],
            "downloadURL": ipa_asset["browser_download_url"],
            "minOSVersion": "17.0",
            "versions": [
                {
                    "version": yt_version,
                    "date": release["published_at"],
                    "size": ipa_asset["size"],
                    "downloadURL": ipa_asset["browser_download_url"],
                    "minOSVersion": "17.0",
                    "localizedDescription": release.get("body", "")
                }
            ]
        }
    ]
}

with open("source.json", "w", encoding="utf-8") as f:
    json.dump(source, f, indent=2)