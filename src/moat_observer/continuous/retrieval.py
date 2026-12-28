"""Opt-in bounded HTTPS retrieval and a network-free fixture adapter."""

from __future__ import annotations

import http.client
import ipaddress
import json
import socket
import ssl
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

from .contracts import WatchSource, public_url

MAX_BYTES = 1_048_576
TIMEOUT = 10
AGENT = "MoatObserver/0.1"
CONTENT_TYPES = {"text/html", "application/xhtml+xml", "text/plain"}


@dataclass(frozen=True)
class FetchResult:
    fetched_at: datetime
    status: str
    transport: str
    content: str | None = None
    content_type: str | None = None
    raw_hash: str | None = None
    http_status: int | None = None
    reason: str | None = None


def _public_addresses(host: str) -> list[str]:
    addresses = sorted(
        {item[4][0] for item in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)}
    )
    if not addresses:
        raise ValueError("no addresses")
    for address in addresses:
        ip = ipaddress.ip_address(address)
        if not ip.is_global or ip.is_multicast or ip.is_reserved:
            raise ValueError("non-public address")
    return addresses


class PinnedHTTPSConnection(http.client.HTTPSConnection):
    def __init__(self, host: str, address: str) -> None:
        super().__init__(host, timeout=TIMEOUT, context=ssl.create_default_context())
        self.address = address

    def connect(self) -> None:
        sock = socket.create_connection((self.address, 443), self.timeout)
        try:
            self.sock = self._context.wrap_socket(sock, server_hostname=self.host)
        except BaseException:
            sock.close()
            raise


def _request(host: str, address: str, path: str) -> tuple[int, str, bytes]:
    connection = PinnedHTTPSConnection(host, address)
    try:
        connection.request(
            "GET",
            path,
            headers={
                "User-Agent": AGENT,
                "Accept-Encoding": "identity",
                "Accept": "text/html, application/xhtml+xml, text/plain",
            },
        )
        response = connection.getresponse()
        content_type = response.getheader("Content-Type", "").split(";")[0].strip().lower()
        if response.getheader("Content-Encoding", "identity").lower() != "identity":
            raise ValueError("encoded response")
        body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise ValueError("response too large")
        return response.status, content_type, body
    finally:
        connection.close()


def fetch_live(source: WatchSource) -> FetchResult:
    import hashlib

    public_url(source.url)
    now = datetime.now(UTC)
    parts = urlsplit(source.url)
    host = parts.hostname or ""
    try:
        address = _public_addresses(host)[0]
        # Robots is the only additional request. Redirects are never followed.
        status, _, robots = _request(host, address, "/robots.txt")
        if status == 200:
            rules = RobotFileParser()
            rules.parse(robots.decode("utf-8", errors="replace").splitlines())
            if not rules.can_fetch(AGENT, source.url):
                return FetchResult(now, "unavailable", "https", reason="robots_denied")
        elif status != 404:
            return FetchResult(
                now, "unavailable", "https", reason="robots_unavailable", http_status=status
            )
        status, content_type, body = _request(host, address, parts.path or "/")
        if status != 200:
            state = "suspected_removal" if status in {404, 410} else "unavailable"
            return FetchResult(now, state, "https", http_status=status, reason="http_status")
        if content_type not in CONTENT_TYPES:
            return FetchResult(
                now, "unavailable", "https", http_status=status, reason="unsupported_content_type"
            )
        return FetchResult(
            now,
            "ok",
            "https",
            body.decode("utf-8", errors="strict"),
            content_type,
            hashlib.sha256(body).hexdigest(),
            status,
        )
    except (OSError, ValueError, http.client.HTTPException):
        return FetchResult(now, "unavailable", "https", reason="network_or_content_error")


def fetch_fixture(source: WatchSource, directory: Path) -> FetchResult:
    import hashlib

    path = directory / f"{source.source_id}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    timestamp = datetime.fromisoformat(data["fetched_at"])
    if timestamp.tzinfo is None:
        raise ValueError("fixture timestamp requires a timezone")
    timestamp = timestamp.astimezone(UTC)
    status = data["status"]
    if status not in {"ok", "unavailable", "not_observed", "suspected_removal"}:
        raise ValueError("invalid fixture status")
    if status != "ok":
        return FetchResult(timestamp, status, "fixture", reason="fixture_status")
    content, content_type = data["content"], data["content_type"]
    raw = content.encode("utf-8")
    if content_type not in CONTENT_TYPES or len(raw) > MAX_BYTES:
        raise ValueError("invalid fixture content")
    return FetchResult(
        timestamp, status, "fixture", content, content_type, hashlib.sha256(raw).hexdigest()
    )
