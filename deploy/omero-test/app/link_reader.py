"""Small, bounded reader for public HTML pages and RSS/Atom feeds."""
import ipaddress
import socket
import urllib.parse
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

MAX_BYTES = 1_000_000
UA = "YaldonianChat/1.0 (+public article reader)"


def _validate(url: str) -> str:
    p = urllib.parse.urlsplit(url)
    if p.scheme not in {"http", "https"} or not p.hostname or p.username or p.password:
        raise ValueError("Only public HTTP(S) URLs are supported")
    if p.port and p.port not in {80, 443}:
        raise ValueError("Only standard web ports are supported")
    for info in socket.getaddrinfo(p.hostname, p.port or (443 if p.scheme == "https" else 80), type=socket.SOCK_STREAM):
        ip = ipaddress.ip_address(info[4][0])
        if not ip.is_global:
            raise ValueError("The URL does not resolve to a public address")
    return url


def _get(url: str, accept: str = "text/html,application/xhtml+xml,text/plain,application/rss+xml,application/atom+xml") -> tuple[str, str, bytes]:
    current = url
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl): return None
    opener=urllib.request.build_opener(NoRedirect)
    for _ in range(5):
        _validate(current)
        req = urllib.request.Request(current, headers={"User-Agent": UA, "Accept": accept})
        try: response=opener.open(req, timeout=12)
        except urllib.error.HTTPError as response:
            if response.status in {301, 302, 303, 307, 308}:
                current = urllib.parse.urljoin(current, response.headers["Location"])
                continue
            raise ValueError(f"Remote page returned HTTP {response.code}") from response
        with response:
            ctype = response.headers.get_content_type()
            if ctype not in {"text/html", "application/xhtml+xml", "text/plain", "application/rss+xml", "application/atom+xml", "application/xml", "text/xml"}:
                raise ValueError("This page format is not supported")
            data = response.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise ValueError("Page is too large to read")
            return current, ctype, data
    raise ValueError("Too many redirects")


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.title=""; self.in_title=False; self.skip=0
    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "nav", "header", "footer", "noscript", "svg"}: self.skip += 1
        if tag == "title": self.in_title=True
        if tag in {"p", "h1", "h2", "h3", "li", "br"}: self.parts.append("\n")
    def handle_endtag(self, tag):
        if tag in {"script", "style", "nav", "header", "footer", "noscript", "svg"} and self.skip: self.skip-=1
        if tag == "title": self.in_title=False
        if tag in {"p", "h1", "h2", "h3", "li"}: self.parts.append("\n")
    def handle_data(self, data):
        if self.in_title: self.title += data
        if not self.skip: self.parts.append(data)


def fetch_article(url: str) -> dict:
    final, ctype, data = _get(url)
    decoded=data.decode("utf-8", "replace")
    if ctype == "text/plain": title=final; body=decoded
    else:
        parser=_Text(); parser.feed(decoded); title=" ".join(parser.title.split()) or final
        body="\n".join(" ".join(x.split()) for x in "".join(parser.parts).splitlines() if x.strip())
    return {"url": final, "title": title[:300], "text": body[:16000]}


def parse_feed(url: str, limit: int = 8) -> list[dict]:
    final, _, data = _get(url, "application/rss+xml,application/atom+xml,application/xml,text/xml")
    root=ET.fromstring(data); out=[]
    for item in root.findall(".//item") + root.findall(".//{http://www.w3.org/2005/Atom}entry"):
        def find(names):
            for name in names:
                e=item.find(name)
                if e is not None and (e.text or "").strip(): return " ".join(e.text.split())
            return ""
        link=find(["link", "{http://www.w3.org/2005/Atom}link"])
        le=item.find("{http://www.w3.org/2005/Atom}link")
        if not link and le is not None: link=le.attrib.get("href", "")
        if link: link=urllib.parse.urljoin(final,link)
        image=find(["{http://search.yahoo.com/mrss/}thumbnail", "{http://search.yahoo.com/mrss/}content"])
        if not image:
            en=item.find("enclosure")
            if en is not None and en.attrib.get("type", "").startswith("image/"): image=en.attrib.get("url", "")
        out.append({"title":find(["title", "{http://www.w3.org/2005/Atom}title"]), "link":link, "published":find(["pubDate", "published", "updated", "{http://www.w3.org/2005/Atom}published"]), "description":find(["description", "summary", "{http://www.w3.org/2005/Atom}summary"])[:700], "image":image})
        if len(out)>=limit: break
    return out
