#!/usr/bin/env python3
"""Reads the public Telegram channel preview (https://t.me/s/<channel>) and writes posts.json:
the newest channel post for every GitHub repository it links to.
No token, no login: only public pages. Python standard library only."""
import json, re, sys, urllib.request
from html.parser import HTMLParser

CHANNEL = "Projium"
OWNER = "Projium"
OUT = "posts.json"
LINK = re.compile(r"https://github\.com/" + re.escape(OWNER) + r"/([A-Za-z0-9._-]+)", re.I)
MAX_TEXT = 280


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.msgs, self.cur, self.depth_text = [], None, 0

    def handle_starttag(self, tag, a):
        a = dict(a)
        cls = (a.get("class") or "").split()
        if tag == "div" and a.get("data-post") and "tgme_widget_message" in cls:
            self.cur = {"post": a["data-post"], "text": [], "links": [], "date": ""}
            self.msgs.append(self.cur)
            self.depth_text = 0
        if self.cur is None:
            return
        if tag == "div" and "tgme_widget_message_text" in cls:
            self.depth_text = 1
        elif self.depth_text and tag == "div":
            self.depth_text += 1
        if self.depth_text:
            if tag == "br":
                self.cur["text"].append("\n")
            if tag == "a" and a.get("href"):
                self.cur["links"].append(a["href"])
        if tag == "time" and a.get("datetime") and not self.cur["date"]:
            self.cur["date"] = a["datetime"]

    def handle_endtag(self, tag):
        if self.cur is not None and self.depth_text and tag == "div":
            self.depth_text -= 1

    def handle_data(self, data):
        if self.cur is not None and self.depth_text:
            self.cur["text"].append(data)


def clean(text):
    lines = [l.strip() for l in text.split("\n")]
    lines = [l for l in lines if l and not re.match(r"^\W*https?://\S+$", l)]  # drop lines that are only a link
    s = " ".join(lines)
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= MAX_TEXT else s[: MAX_TEXT - 1].rstrip() + "…"


def build(html):
    p = Page()
    p.feed(html)
    best = {}
    for m in p.msgs:
        full = "".join(m["text"]) + " " + " ".join(m["links"])
        num = m["post"].split("/")[-1]
        if not num.isdigit() or not m["date"]:
            continue
        for repo in {x.group(1).lower().removesuffix(".git") for x in LINK.finditer(full)}:
            old = best.get(repo)
            if old is None or int(num) > old["id"]:
                best[repo] = {"id": int(num), "date": m["date"], "text": clean("".join(m["text"])),
                              "url": f"https://t.me/{CHANNEL}/{num}"}
    return {"channel": f"https://t.me/{CHANNEL}", "posts": {k: best[k] for k in sorted(best)}}


def main():
    if len(sys.argv) > 1:  # test mode: a saved HTML file
        html = open(sys.argv[1], encoding="utf-8").read()
    else:
        req = urllib.request.Request(f"https://t.me/s/{CHANNEL}", headers={"User-Agent": "Mozilla/5.0 (projium-site-sync)"})
        html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    if "tgme_widget_message" not in html:
        print("no messages found in the page; keeping the old posts.json")
        return 0
    data = build(html)
    new = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    try:
        old = open(OUT, encoding="utf-8").read()
    except OSError:
        old = ""
    # a repo that disappeared from the last ~20 posts keeps its old entry
    try:
        prev = json.loads(old).get("posts", {})
        for k, v in prev.items():
            data["posts"].setdefault(k, v)
        new = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    except (ValueError, AttributeError):
        pass
    if new != old:
        open(OUT, "w", encoding="utf-8").write(new)
        print("posts.json updated:", ", ".join(data["posts"]) or "(empty)")
    else:
        print("no change")
    return 0


if __name__ == "__main__":
    sys.exit(main())
