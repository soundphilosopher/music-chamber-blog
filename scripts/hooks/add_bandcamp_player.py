"""
Add Bandcamp Player Hook for Music Chamber.

An MkDocs ``on_page_content`` hook that embeds a Bandcamp mini-player
beneath every release heading on *pinned* release-list pages.

For each release heading (``<h3>``) the hook:

1. Searches Bandcamp for the whole ``Artist - Title`` heading text.
2. Picks the first album in the results that has tracks and was released in
   the page's release week (Saturday to Friday, ending on the page ``date``).
3. Injects an ``<iframe>`` embed player (wrapped in a
   ``<p class="bandcamp-player">``) into the description paragraph
   that follows the heading.

Only pages whose source path ends with ``releases.md`` **and** whose
front-matter contains ``bandcamp: true`` are processed — regular
weekly posts are left untouched.
"""

import logging
import time

from datetime import date, datetime, timedelta, timezone
from random import uniform
from typing import Any

from bs4 import BeautifulSoup, Tag
from curl_cffi.requests import Session
from curl_cffi.requests.exceptions import RequestException
from mkdocs.config import Config
from mkdocs.structure import files, pages


# No f-string needed — the logger name is a plain string literal.
log = logging.getLogger("mkdocs.hooks.add_bandcamp_player")

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

BANDCAMP_FUZZY_SEARCH_URL = "https://bandcamp.com/api/fuzzysearch/2/app_autocomplete"
"""Bandcamp autocomplete endpoint used to look up albums by name."""

BANDCAMP_ALBUM_LOOKUP_URL = "https://bandcamp.com/api/mobile/25/tralbum_details"
"""Bandcamp endpoint used to look up album details by ID."""

EMBED_PLAYER_BASE_URL = "https://bandcamp.com/EmbeddedPlayer"
"""Base URL for constructing Bandcamp ``<iframe>`` embed sources."""

REQUEST_DELAY_SECONDS: float = round(uniform(0.8, 1.5), 2)
"""Polite delay after each search request to avoid rate-limiting."""

MAX_RETRIES: int = 3
"""Maximum number of attempts when Bandcamp responds with HTTP 429."""

PLAYER_COLORS: dict[str, tuple[str, str]] = {
    "bandcamp-player--light": ("ffffff", "0687f5"),
    "bandcamp-player--dark": ("333333", "0f91ff"),
}
"""Player CSS class mapped to its (background, link) hex colors."""


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _get_json(session: Session, url: str, params: dict[str, Any]) -> dict[str, Any]:
    """GET *url* and return the decoded JSON body.

    Retries up to :data:`MAX_RETRIES` times when Bandcamp responds with
    HTTP 429, and honours the ``Retry-After`` response header when present.

    Args:
        session: A :class:`~curl_cffi.requests.Session` to reuse across calls.
        url: The Bandcamp API endpoint.
        params: Query parameters for the request.

    Returns:
        The response body, or an empty dict if the request failed.
    """
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = session.get(url, params=params, impersonate="chrome")
        except RequestException:
            log.exception("Bandcamp request failed for %r", params)
            return {}

        if response.status_code == 429:
            retry_after = float(response.headers.get("Retry-After") or 0)
            wait = retry_after + REQUEST_DELAY_SECONDS
            log.debug(
                "Bandcamp rate limit hit for %r (attempt %d/%d), retrying in %.1fs",
                params, attempt, MAX_RETRIES, wait,
            )
            time.sleep(wait)
            continue

        if response.status_code != 200:
            log.warning("Bandcamp returned HTTP %d for %r", response.status_code, params)
            return {}

        return response.json()

    log.warning("Bandcamp rate limit not lifted, giving up on %r", params)
    return {}


def _is_released_in(album: dict[str, Any], release_week: list[date]) -> bool:
    """Return ``True`` when *album* has tracks and came out in *release_week*.

    Args:
        album: Album details from the Bandcamp mobile API. Its
            ``release_date`` is a Unix timestamp (UTC) and may be missing.
        release_week: The dates of the release week.
    """
    timestamp = album.get("release_date")
    if not album.get("tracks") or timestamp is None:
        return False

    return datetime.fromtimestamp(timestamp, tz=timezone.utc).date() in release_week


def _find_album(query: str, release_week: list[date], session: Session) -> dict[str, Any] | None:
    """Search Bandcamp for *query* and return the first album of that week.

    Args:
        query: The full ``Artist - Title`` heading text.
        release_week: The dates of the release week.
        session: A :class:`~curl_cffi.requests.Session` to reuse across calls.

    Returns:
        The raw search result of the first album released in
        *release_week*, or ``None`` if there is none.
    """
    search = _get_json(
        session,
        BANDCAMP_FUZZY_SEARCH_URL,
        {"q": query, "param_with_locations": "true"},
    )
    time.sleep(REQUEST_DELAY_SECONDS)

    for result in search.get("results", []):
        if result.get("type") != "a":
            continue

        album = _get_json(
            session,
            BANDCAMP_ALBUM_LOOKUP_URL,
            {"band_id": result["band_id"], "tralbum_id": result["id"], "tralbum_type": "a"},
        )
        if _is_released_in(album, release_week):
            log.debug("Matched %r for heading %r", result.get("name"), query)
            return result

    log.debug("Cannot find Bandcamp album for %r", query)
    return None


def _build_player_embed(album: dict[str, Any], soup: BeautifulSoup) -> Tag:
    """Create the ``<p class="bandcamp-player">`` element for *album*.

    The returned structure looks like::

        <p class="bandcamp-player">
          <iframe class="bandcamp-player--light" ... seamless>
            <a href="...">Album Name by Band Name</a>
          </iframe>
          <iframe class="bandcamp-player--dark" ... seamless>
            <a href="...">Album Name by Band Name</a>
          </iframe>
        </p>

    Args:
        album: Raw Bandcamp search result used to populate the embed URL
            and fallback link.
        soup: The parent BeautifulSoup document (used to create new tags).

    Returns:
        A ``<p>`` :class:`Tag` ready to be appended into the DOM.
    """
    p_tag = soup.new_tag("p", attrs={"class": "bandcamp-player"})

    for player_class, (bg_color, link_color) in PLAYER_COLORS.items():
        iframe = soup.new_tag(
            "iframe",
            attrs={
                "class": player_class,
                "src": (
                    f"{EMBED_PLAYER_BASE_URL}"
                    f"/album={album['id']}"
                    f"/size=small"
                    f"/bgcol={bg_color}"
                    f"/linkcol={link_color}"
                    f"/transparent=true/"
                ),
                "loading": "lazy",
                "seamless": "",
            },
        )
        fallback_link = soup.new_tag(
            "a",
            href=album.get("url"),
            string=f"{album.get('name')} by {album.get('band_name')}",
        )
        iframe.append(fallback_link)
        p_tag.append(iframe)

    return p_tag


# ---------------------------------------------------------------------------
# MkDocs hook entry point
# ---------------------------------------------------------------------------


def on_page_content(html: str, page: pages.Page, config: Config, files: files.Files) -> str:
    """MkDocs hook: embed Bandcamp players on release-list pages.

    Skips pages that are not ``releases.md`` inside the ``posts/``
    directory tree, or whose front-matter does not set ``bandcamp: true``.

    For every release heading on a qualifying page the hook queries Bandcamp,
    and — when a match is found — appends an embedded mini-player to the
    first ``<p>`` sibling (the release description).

    Args:
        html: The rendered HTML content of the page.
        page: The MkDocs Page object.
        config: The global MkDocs config dict.
        files: The MkDocs Files collection.

    Returns:
        The (potentially modified) HTML string.
    """
    src = page.file.src_path

    if not (src.endswith("releases.md") and src.startswith("posts")):
        return html

    if not page.meta.get("bandcamp", False):
        return html

    release_friday = page.meta.get("date")
    if not release_friday:
        log.warning("Pinned release list %r has no date in front-matter", src)
        return html

    # Saturday to Friday, ending on the page date.
    release_week = [release_friday - timedelta(days) for days in range(6, -1, -1)]
    log.info(
        "Embedding Bandcamp players for pinned page: %s (week of %s - %s)",
        src, release_week[0], release_week[-1],
    )

    soup = BeautifulSoup(html, "html.parser")
    headings = soup.find_all("h3")

    if not headings:
        return html

    embedded = 0

    # Reuse a single session for all requests on this page to benefit
    # from HTTP keep-alive and reduced TLS handshake overhead.
    with Session() as session:
        for h3 in headings:
            query = h3.get_text().strip()
            album = _find_album(query, release_week, session)
            if album is None:
                continue

            description = h3.find_next_sibling("p")
            if description is None:
                log.warning("No <p> sibling found for heading %r - skipping player", query)
                continue

            description.append(_build_player_embed(album, soup))
            embedded += 1

    print(f"\n\n  Bandcamp player embedded: {embedded}/{len(headings)}\n\n")

    return str(soup)
