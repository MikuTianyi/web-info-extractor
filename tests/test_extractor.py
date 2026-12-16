import sys
from unittest.mock import Mock

import pytest
import requests

from web_info_extractor import PageInfo, WebInfoExtractor, main, parse_html

URL = "https://example.com/"


def test_order_and_filtering():
    html = """
    <title> 文档 </title>
    <a href="/z">Z</a><a href="https://example.com/z">again</a>
    <a href="guide">guide</a><a href="//other.org/">other</a>
    <a href="http://example.org/a">A</a><a href="  ">empty</a>
    <a href="mailto:test@example.com">mail</a><a href="http://[bad">bad</a>
    """
    page = parse_html(html, URL + "docs/")
    assert page.title == "文档"
    assert page.links == [
        URL + "z",
        URL + "docs/guide",
        "https://other.org/",
        "http://example.org/a",
    ]
    assert page.count == 4


def test_missing_title():
    assert parse_html('<a href="/docs">Docs</a>', URL) == PageInfo("", [URL + "docs"])


def test_no_links():
    html = '<title>Empty</title><a>none</a><a href="javascript:void(0)">skip</a>'
    assert parse_html(html, URL) == PageInfo("Empty", [])


def test_cli_uses_redirect_target(monkeypatch, capsys):
    response = Mock(
        url=URL + "v2/", content=b'<title>Docs</title><a href="api">API</a>'
    )
    get = Mock(return_value=response)
    monkeypatch.setattr(requests, "get", get)
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", URL])
    main()
    get.assert_called_once_with(URL, timeout=10)
    response.raise_for_status.assert_called_once_with()
    assert (
        capsys.readouterr().out
        == "Title: Docs\nLinks: 1\n- https://example.com/v2/api\n"
    )


def test_http_error(monkeypatch):
    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError("404")
    monkeypatch.setattr(requests, "get", Mock(return_value=response))
    with pytest.raises(requests.HTTPError, match="404"):
        WebInfoExtractor().extract(URL)


def test_timeout(monkeypatch, capsys):
    monkeypatch.setattr(requests, "get", Mock(side_effect=requests.Timeout("timeout")))
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", URL])
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 1
    assert "Request failed: timeout" in capsys.readouterr().err


@pytest.mark.parametrize(
    "href",
    [
        "ftp://example.org/file",
        "https://bad host/x",
        "https://example.org:99999/",
        "https://example.org:abc/path",
        "https://",
        "http:///path",
        "//",
        "//bad host/docs",
        "https://bad\thost/path",
    ],
)
def test_invalid_link_does_not_replace_or_hide_valid_links(href):
    html = f'<a href="/first">A</a><a href="{href}">bad</a><a href="/last">B</a>'
    assert parse_html(html, URL).links == [URL + "first", URL + "last"]


def test_valid_ports_and_ipv6():
    html = '<a href="//[::1]:8080/docs">local</a><a href="https://host:443/">site</a>'
    assert parse_html(html, URL).links == [
        "https://[::1]:8080/docs",
        "https://host:443/",
    ]
