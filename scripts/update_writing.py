"""Rewrite the writing section of README.md from the blog's RSS feed.

The newest posts become cover cards, using the share image the site already makes for
each post, and the next few become a dated list. Only the text between the two markers
in README.md changes. Standard library only, so the workflow needs no install step.
"""

from __future__ import annotations

import html
import sys
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlparse

FEED_URL = "https://jacquesthibodeau.com/rss/"
SITE = "https://jacquesthibodeau.com"
START = "<!-- writing:start -->"
END = "<!-- writing:end -->"
CARDS = 4
LISTED = 6


@dataclass(frozen=True)
class Post:
    title: str
    url: str
    date: str

    @property
    def slug(self) -> str:
        return urlparse(self.url).path.strip("/")

    @property
    def card(self) -> str:
        return f"{SITE}/og/{self.slug}/image.png"


def parse_feed(xml_text: str) -> list[Post]:
    """Return the feed's posts, newest first, skipping any item without a title or link."""
    posts = []
    for item in ET.fromstring(xml_text).iter("item"):
        title = (item.findtext("title") or "").strip()
        url = (item.findtext("link") or "").strip()
        if not title or not url.startswith(SITE + "/"):
            continue
        published = parsedate_to_datetime(item.findtext("pubDate") or "")
        posts.append((published, Post(title, url, f"{published:%b} {published.day}, {published.year}")))
    posts.sort(key=lambda pair: pair[0], reverse=True)
    return [post for _, post in posts]


def render(posts: list[Post]) -> str:
    """Build the block that goes between the markers."""
    if len(posts) < CARDS:
        raise ValueError(f"the feed has {len(posts)} posts, and the section needs at least {CARDS}")
    lines = ['<p align="center">']
    for index, post in enumerate(posts[:CARDS]):
        alt = html.escape(f"{post.title} ({post.date})", quote=True)
        lines.append(f'  <a href="{post.url}"><img src="{post.card}" alt="{alt}" width="49%"></a>')
        if index % 2 == 1 and index < CARDS - 1:
            lines.append("  <br>")
    lines.append("</p>")
    earlier = posts[CARDS : CARDS + LISTED]
    if earlier:
        lines.append("")
        for post in earlier:
            title = html.escape(post.title, quote=False).replace("[", "\\[").replace("]", "\\]")
            lines.append(f"- [{title}]({post.url}) <sub>{post.date}</sub>")
    return "\n".join(lines)


def replace_section(readme: str, block: str) -> str:
    """Swap the text between the markers for the new block, leaving the rest untouched."""
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise ValueError("README.md needs exactly one writing:start and one writing:end marker")
    head, rest = readme.split(START)
    _, tail = rest.split(END)
    return f"{head}{START}\n{block}\n{END}{tail}"


def main() -> int:
    readme_path = Path(__file__).resolve().parent.parent / "README.md"
    request = urllib.request.Request(FEED_URL, headers={"User-Agent": "profile-readme-updater"})
    with urllib.request.urlopen(request, timeout=30) as response:
        feed = response.read().decode("utf-8")
    old = readme_path.read_text(encoding="utf-8")
    new = replace_section(old, render(parse_feed(feed)))
    if new == old:
        print("README.md is already up to date")
        return 0
    readme_path.write_text(new, encoding="utf-8")
    print("README.md updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
