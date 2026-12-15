"""Read only named product documents, never execute or follow their contents."""

import hashlib
import http.client
import ipaddress
import re
import socket
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from .inventory import linked

LIMIT = 1024 * 1024


class VisibleText(HTMLParser):
    hidden = {"script", "style", "noscript", "template", "head", "svg"}
    blocks = {"p", "div", "section", "article", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6"}

    def __init__(self):
        super().__init__()
        self.parts = []
        self.depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.hidden:
            self.depth += 1
        if not self.depth:
            if tag in self.blocks:
                self.parts.append("\n")
            if tag == "li":
                self.parts.append("- ")
            if tag in ("h2", "h3", "h4"):
                self.parts.append("## ")
            if tag in ("td", "th"):
                self.parts.append(" | ")

    def handle_endtag(self, tag):
        if tag in self.hidden:
            self.depth = max(0, self.depth - 1)
        if tag in self.blocks and not self.depth:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.depth:
            self.parts.append(re.sub(r"\s+", " ", data))


class PublicPage(http.client.HTTPSConnection):
    """Keep the original hostname for TLS and connect only to a checked address."""

    def connect(self):
        for family, kind, proto, _, address in socket.getaddrinfo(
                self.host, 443, type=socket.SOCK_STREAM):
            ip = ipaddress.ip_address(address[0])
            if not ip.is_global or ip.is_multicast:
                raise ValueError("Expected a public HTTPS page / 仅支持公开网页")
            with socket.socket(family, kind, proto) as sock:
                sock.settimeout(self.timeout)
                try:
                    sock.connect(address)
                except OSError:
                    continue
                self.sock = self._context.wrap_socket(sock, server_hostname=self.host)
                return
        raise ValueError("Could not connect / 无法连接")


def page(url):
    parts = urlsplit(url)
    if (parts.scheme != "https" or not parts.hostname or parts.username is not None
            or parts.port not in (None, 443) or parts.query or parts.fragment or not url.isascii()):
        raise ValueError("Use a plain public HTTPS URL without credentials, query or fragment")
    client = PublicPage(parts.hostname, timeout=12)
    try:
        client.request("GET", parts.path or "/", headers={"User-Agent": "SoftwareAnalysisLab/1"})
        response = client.getresponse()
        mime = response.headers.get_content_type()
        if response.status != 200 or mime not in ("text/plain", "text/markdown", "text/html"):
            raise ValueError(f"Expected a direct text page / 需要直达文本页面: {response.status} {mime}")
        return response.read(LIMIT + 1), mime == "text/html"
    except http.client.HTTPException as exc:
        raise ValueError("Unable to read product page / 网页读取失败") from exc
    finally:
        client.close()


def document(source, online):
    if "://" in source:
        if not online:
            raise ValueError("URLs require --online / 网络资料需要明确指定 --online")
        data, html = page(source)
        label = source
    else:
        path = Path(source)
        if linked(path) or not path.is_file() or path.suffix.lower() not in {".md", ".txt", ".htm", ".html"}:
            raise ValueError("Expected a regular .md, .txt or .html file / 请指定文本资料")
        with path.open("rb") as stream:
            data = stream.read(LIMIT + 1)
        label = path.name
        html = path.suffix.lower() in {".htm", ".html"}
    if len(data) > LIMIT or b"\0" in data:
        raise ValueError("Expected text up to 1 MiB / 文本上限 1 MiB")
    text = data.decode("utf-8-sig")
    if html:
        parser = VisibleText()
        parser.feed(text)
        parser.close()
        text = "\n".join(s for s in "".join(parser.parts).splitlines() if s.strip())
    lines = []
    fenced = False
    for number, raw in enumerate(text.splitlines(), 1):
        if not html and raw.lstrip().startswith(("~~~", chr(96) * 3)):
            fenced = not fenced
            continue
        if not fenced and raw.strip():
            lines.append((number, " ".join(raw.split())))
    if not lines:
        raise ValueError("No usable text / 没有可分析的正文")
    return label, hashlib.sha256(data).hexdigest(), "block" if html else "line", lines
