"""Free, zero-API-key topic researcher using Wikipedia REST and DuckDuckGo APIs."""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from src.config_loader import PROJECT_ROOT, load_config

USER_AGENT = "Mobile3DVideoFactory/1.0 (https://github.com/ranakoushik12; educational-automation)"
OUTPUT_RESEARCH = PROJECT_ROOT / "output" / "research.json"

STOPWORDS = {
    "why", "how", "what", "when", "where", "who", "which", "do", "does", "did",
    "can", "cant", "can't", "could", "would", "should", "is", "are", "was",
    "were", "the", "a", "an", "you", "your", "yourself", "we", "our", "of",
    "in", "on", "to", "for", "with", "happens", "if", "really", "actually",
}


def _http_get_json(url: str, timeout: int = 12) -> dict[str, Any] | list[Any] | None:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def _clean_text(text: str) -> str:
    text = re.sub(r"\[[^\]]+\]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _split_clean_facts(text: str, limit: int = 8) -> list[str]:
    cleaned = _clean_text(text)
    parts = re.split(r"(?<=[.!?])\s+", cleaned)
    facts: list[str] = []
    for part in parts:
        p = part.strip()
        if len(p) >= 25 and not p.lower().startswith(("see also", "references")):
            facts.append(p)
        if len(facts) >= limit:
            break
    return facts


def _extract_keyword_candidates(topic: str) -> list[str]:
    cleaned = re.sub(r"[^\w\s'-]", " ", topic).strip()
    words = [w for w in cleaned.split() if w.lower() not in STOPWORDS and len(w) > 2]
    candidates: list[str] = [cleaned]
    if words:
        candidates.append(" ".join(words))
        if len(words) > 1:
            candidates.append(words[0])
            candidates.append(words[-1])
        # Simple morphological variants for verbs like tickle -> tickling
        for w in words[:2]:
            lw = w.lower()
            if lw.endswith("e") and len(lw) > 4:
                candidates.append(lw[:-1] + "ing")
            elif len(lw) > 3:
                candidates.append(lw + "s")
    deduped: list[str] = []
    for c in candidates:
        c_norm = c.strip()
        if c_norm and c_norm not in deduped:
            deduped.append(c_norm)
    return deduped


def search_duckduckgo(topic: str) -> dict[str, Any]:
    """Query DuckDuckGo Instant Answer API (free, no key) across topic and keyword variants."""
    facts: list[str] = []
    sources: list[dict[str, str]] = []
    wiki_titles: list[str] = []

    for query in _extract_keyword_candidates(topic)[:4]:
        url = f"https://api.duckduckgo.com/?q={urllib.parse.quote(query)}&format=json&no_html=1&skip_disambig=1"
        data = _http_get_json(url)
        if not isinstance(data, dict):
            continue
        abstract = _clean_text(data.get("AbstractText", ""))
        if abstract:
            for f in _split_clean_facts(abstract, limit=6):
                if f not in facts:
                    facts.append(f)
        src_url = data.get("AbstractURL", "")
        src_name = data.get("AbstractSource", "DuckDuckGo Instant Answer")
        if src_url:
            if "wikipedia.org/wiki/" in src_url:
                slug = src_url.split("wikipedia.org/wiki/")[-1]
                wiki_titles.append(urllib.parse.unquote(slug).replace("_", " "))
            entry = {"title": f"{src_name}: {data.get('Heading') or query}", "url": src_url, "provider": src_name}
            if entry not in sources:
                sources.append(entry)
        if facts:
            break

    return {"facts": facts, "sources": sources, "wiki_titles": wiki_titles}


def search_wikipedia(topic: str, extra_titles: list[str] | None = None) -> dict[str, Any]:
    """Fetch Wikipedia REST summaries (and MediaWiki search when available)."""
    sources: list[dict[str, str]] = []
    facts: list[str] = []
    summary = ""
    page_title = topic

    candidate_titles: list[str] = list(extra_titles or [])

    # Try Wikipedia MediaWiki search API
    for q in _extract_keyword_candidates(topic)[:2]:
        search_url = (
            "https://en.wikipedia.org/w/api.php?action=query&list=search&format=json"
            f"&srlimit=3&srsearch={urllib.parse.quote(q)}"
        )
        search_data = _http_get_json(search_url)
        if isinstance(search_data, dict):
            for hit in search_data.get("query", {}).get("search", []):
                title = hit.get("title")
                if title and title not in candidate_titles:
                    candidate_titles.append(title)
            if candidate_titles:
                break

    for c in _extract_keyword_candidates(topic):
        if c.title() not in candidate_titles:
            candidate_titles.append(c.title())

    for title in candidate_titles[:5]:
        slug = urllib.parse.quote(title.replace(" ", "_"))
        summary_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}"
        page_data = _http_get_json(summary_url)
        if isinstance(page_data, dict) and page_data.get("extract") and page_data.get("type") != "disambiguation":
            extract = _clean_text(page_data["extract"])
            if not summary:
                page_title = page_data.get("title", title)
                summary = extract
            for f in _split_clean_facts(extract, limit=6):
                if f not in facts:
                    facts.append(f)
            page_url = (
                page_data.get("content_urls", {}).get("desktop", {}).get("page")
                or f"https://en.wikipedia.org/wiki/{slug}"
            )
            src = {"title": page_data.get("title", title), "url": page_url, "provider": "Wikipedia"}
            if src not in sources:
                sources.append(src)
            if len(facts) >= 2:
                break

    return {
        "page_title": page_title,
        "summary": summary,
        "facts": facts[:10],
        "sources": sources,
    }


def research_topic(topic: str, output_path: Path = OUTPUT_RESEARCH) -> dict[str, Any]:
    """Gather factual background and source citations for a video topic."""
    ddg = search_duckduckgo(topic)
    wiki = search_wikipedia(topic, extra_titles=ddg.get("wiki_titles"))

    facts: list[str] = []
    for item in wiki["facts"] + ddg["facts"]:
        if item not in facts:
            facts.append(item)

    sources = wiki["sources"] + [s for s in ddg["sources"] if s not in wiki["sources"]]

    if not facts:
        facts = [
            f"{topic} involves fascinating physical and biological mechanisms happening faster than most people notice.",
            "Scientists study these processes using controlled experiments, imaging, and physical measurements.",
        ]
    if not sources:
        sources = [
            {
                "title": f"Topic overview for {topic}",
                "url": f"https://en.wikipedia.org/wiki/Special:Search?search={urllib.parse.quote(topic)}",
                "provider": "Wikipedia Search",
            }
        ]

    payload = {
        "topic": topic,
        "matched_subject": wiki["page_title"],
        "summary": wiki["summary"] or facts[0],
        "facts": facts[:10],
        "sources": sources,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def main() -> None:
    cfg = load_config()
    result = research_topic(cfg["video_topic"])
    print(f"[research] Topic: {result['topic']} | Match: {result['matched_subject']} | Facts: {len(result['facts'])} | Sources: {len(result['sources'])}")


if __name__ == "__main__":
    main()
