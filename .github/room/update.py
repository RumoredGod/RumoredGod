"""Keeps the room in step with the merged pull requests.

update.py --check   ask GitHub for the list, say whether it changed
update.py           the same, then rebuild the pictures and the README if it did
The new page is built in a temporary folder, checked, and only then copied over the old one."""
import json, os, re, shutil, sys, tempfile, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = HERE / "data.json"
USER = "RumoredGod"
API = "https://api.github.com/search/issues?per_page=100&q=" + "+".join([f"author:{USER}", "is:pr", "is:merged", "is:public", f"-user:{USER}"])
LINK = re.compile(r"https://github\.com/([\w.-]+)/([\w.-]+)/pull/\d+")
PICTURES = ("room", "room-phone", "screen", "window")
LIMIT = 700 * 1024


def ask(url):
    if os.environ.get("ROOM_TEST_API"):
        return json.loads(Path(os.environ["ROOM_TEST_API"]).read_text(encoding="utf-8"))
    head = {"User-Agent": "room", "Accept": "application/vnd.github+json"}
    if os.environ.get("GH_TOKEN"):
        head["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=30) as r:
        return json.load(r)


def merged():
    items, page = [], 1
    while True:
        got = ask(f"{API}&page={page}")
        if got.get("incomplete_results"):
            raise OSError("GitHub returned an incomplete list")
        items += got["items"]
        if len(items) >= got["total_count"] or not got["items"] or page == 10:
            break
        page += 1
    out = {}
    for i in items:
        m, at = LINK.fullmatch(i["html_url"]), (i.get("pull_request") or {}).get("merged_at")
        if m and at and m[1].lower() != USER.lower():
            out[i["html_url"]] = {"repo": m[2], "full": f"{m[1]}/{m[2]}", "title": " ".join(i["title"].split()), "url": i["html_url"], "at": at}
    return sorted(out.values(), key=lambda p: (p["at"], p["url"]))


def good(folder, prs):
    """Every picture is there, opens as XML and is not too heavy; the README links to the newest work."""
    for name in PICTURES:
        for p in (folder / "room" / f"{name}.svg", folder / "room" / "still" / f"{name}.svg"):
            ET.parse(p)
            if p.stat().st_size > LIMIT:
                raise ValueError(f"{p.name} is too heavy: {p.stat().st_size // 1024} KB")
    text = (folder / "README.md").read_text(encoding="utf-8")
    missing = [p["url"] for p in prs[-12:] if p["url"] not in text]
    if missing or f"{len(prs)} times" not in text:
        raise ValueError(f"README does not match the list: {missing}")


def tell(changed, n):
    print(f"merged: {n}, changed: {changed}")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"changed={'true' if changed else 'false'}\ncount={n}\n")


def main():
    old = json.loads(DATA.read_text(encoding="utf-8"))
    try:
        new = merged()
    except (OSError, KeyError, ValueError) as e:
        print(f"no answer from GitHub, the page stays as it is: {e}")
        return tell(False, len(old))
    if new == old or not new:
        return tell(False, len(old))
    if len(new) < len(old) and os.environ.get("ROOM_ALLOW_FEWER") != "true":
        print(f"the list got shorter ({len(old)} to {len(new)}), the page stays as it is; run by hand with 'fewer' to accept it")
        return tell(False, len(old))
    if "--check" in sys.argv:
        return tell(True, len(new))
    before = DATA.read_bytes()
    DATA.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    try:
        sys.path.insert(0, str(HERE))
        import build
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            build.build(len(new), t)
            good(t, new)
            shutil.copytree(t / "room", ROOT / "room", dirs_exist_ok=True)
            shutil.copyfile(t / "README.md", ROOT / "README.md")
    except BaseException:
        DATA.write_bytes(before)
        raise
    tell(True, len(new))


if __name__ == "__main__":
    main()
