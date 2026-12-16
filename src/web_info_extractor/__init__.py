"""Extract the title and ordered links from one web page."""

import argparse
from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup


@dataclass
class PageInfo:
    title: str
    links: list[str]

    @property
    def count(self) -> int:
        return len(self.links)


def parse_html(html: bytes | str, base_url: str) -> PageInfo:
    """Resolve links relative to the final response URL, preserving document order."""
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else ""
    links = {}
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        if not href or any(char.isspace() for char in href):
            continue
        try:
            raw = urlsplit(href)
            # urljoin can turn a bare scheme or "//" into the current page.
            if (raw.scheme or href.startswith("//")) and not raw.hostname:
                continue
            url = urljoin(base_url, href)
            parts = urlsplit(url)
            # Reading port validates both its syntax and its numeric range.
            _ = parts.port
        except ValueError:
            continue
        if parts.scheme in ("http", "https") and parts.hostname:
            links[url] = None
    return PageInfo(title, list(links))


class WebInfoExtractor:
    def extract(self, url: str) -> PageInfo:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return parse_html(response.content, response.url)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="HTTP or HTTPS page URL")
    args = parser.parse_args()
    try:
        page = WebInfoExtractor().extract(args.url)
    except requests.RequestException as error:
        parser.exit(1, f"Request failed: {error}\n")
    print(f"Title: {page.title}")
    print(f"Links: {page.count}")
    for link in page.links:
        print(f"- {link}")
