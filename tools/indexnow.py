#!/usr/bin/env python3
"""Submit new and changed pages to IndexNow (Bing, Yandex and others).

Run by .github/workflows/indexnow.yml after every push to main.

  python3 tools/indexnow.py            changed pages of the push (BEFORE..AFTER env)
  python3 tools/indexnow.py --all      every URL from both sitemaps

Only URLs listed in a site's sitemap.xml are submitted, so noindex pages
(thanks, etc.) never go out.
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

KEY = "450044b2e69aac0de43f4a2e0c4e8399"
ENDPOINT = "https://api.indexnow.org/indexnow"
SITES = [
    {"host": "hrme.ae", "root": "public"},
    {"host": "ksa.hrme.ae", "root": "ksa/public"},
]
# A push that touches these files resubmits everything.
FULL_TRIGGERS = {".github/workflows/indexnow.yml", "tools/indexnow.py"}
ZERO_SHA = "0" * 40
# Cloudflare answers 403 to the default Python user agent.
UA = "Mozilla/5.0 (compatible; hrme-indexnow/1.0; +https://hrme.ae/)"


def sitemap_urls(root):
    with open(os.path.join(root, "sitemap.xml"), encoding="utf-8") as f:
        return re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", f.read())


def changed_files():
    before = os.environ.get("BEFORE", "")
    after = os.environ.get("AFTER", "HEAD")
    if not before or before == ZERO_SHA:
        return None
    try:
        out = subprocess.run(
            ["git", "diff", "--name-only", "--diff-filter=ACMR", before, after],
            check=True, capture_output=True, text=True,
        ).stdout
    except subprocess.CalledProcessError:
        return None
    return [line.strip() for line in out.splitlines() if line.strip()]


def file_to_url(path, site):
    prefix = site["root"] + "/"
    if not path.startswith(prefix) or not path.endswith(".html"):
        return None
    rel = path[len(prefix):]
    if rel == "index.html":
        rel = ""
    elif rel.endswith("/index.html"):
        rel = rel[: -len("index.html")]
    return "https://%s/%s" % (site["host"], rel)


def wait_for_key(host):
    """The key file must be live before search engines can verify it."""
    url = "https://%s/%s.txt" % (host, KEY)
    for _ in range(20):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=15) as r:
                if r.read().decode().strip() == KEY:
                    return True
        except Exception:
            pass
        time.sleep(15)
    return False


def submit(host, urls):
    body = json.dumps({
        "host": host,
        "key": KEY,
        "keyLocation": "https://%s/%s.txt" % (host, KEY),
        "urlList": urls,
    }).encode()
    req = urllib.request.Request(
        ENDPOINT, data=body,
        headers={"Content-Type": "application/json; charset=utf-8",
                 "User-Agent": UA},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def main():
    full = "--all" in sys.argv
    files = None if full else changed_files()
    if files is None or FULL_TRIGGERS & set(files):
        full = True

    failed = False
    for site in SITES:
        listed = sitemap_urls(site["root"])
        if full:
            urls = listed
        else:
            wanted = {file_to_url(f, site) for f in files}
            urls = [u for u in listed if u in wanted]
        if not urls:
            print("%s: nothing to submit" % site["host"])
            continue
        if not wait_for_key(site["host"]):
            print("%s: key file is not live, skipped" % site["host"])
            failed = True
            continue
        status = submit(site["host"], urls)
        print("%s: %d URLs submitted, HTTP %s" % (site["host"], len(urls), status))
        for u in urls:
            print("  " + u)
        if status not in (200, 202):
            failed = True
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
