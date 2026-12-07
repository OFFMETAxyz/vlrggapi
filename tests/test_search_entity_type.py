"""Fork-only: each search entry names its entity type.

Events and series share ``results.events`` and their ids share one number space
(``/event/85`` and ``/series/85`` are different things), so a caller needs the
type to tell a series row from an event.
"""

from api.scrapers.search import parse_search_results
from utils.html_parsers import parse_html

MARKUP = """
<html><body>
  <a class="sr-row" href="/player/9/tenz"><span class="sr-name">TenZ</span></a>
  <a class="sr-row" href="/team/2/sentinels"><span class="sr-name">Sentinels</span></a>
  <a class="sr-row" href="/event/2748/sentinels-invitational-2025">
    <span class="sr-name">Sentinels Invitational 2025</span><span class="sr-sub">Dec 4 – Dec 7, 2025</span>
  </a>
  <a class="sr-row" href="/series/85/valorant-challengers-league-2026">
    <span class="sr-name">Valorant Challengers League 2026</span><span class="sr-sub">Jan 2 – Jul 30, 2026</span>
  </a>
</body></html>
"""

LEGACY = """
<html><body>
  <a class="search-item" href="/search/r/event/2748/x"><div class="search-item-title">Sentinels Invitational 2025</div></a>
  <a class="search-item" href="/search/r/series/85/x"><div class="search-item-title">VCL 2026</div></a>
</body></html>
"""


def test_every_entry_names_its_type():
    results = parse_search_results(parse_html(MARKUP))

    assert [p["type"] for p in results["players"]] == ["player"]
    assert [t["type"] for t in results["teams"]] == ["team"]
    assert [(e["id"], e["type"]) for e in results["events"]] == [("2748", "event"), ("85", "series")]


def test_legacy_cards_name_their_type_too():
    results = parse_search_results(parse_html(LEGACY))

    assert [(e["id"], e["type"]) for e in results["events"]] == [("2748", "event"), ("85", "series")]
