"""Answers one question about Pawan's work with passages from his project pages, and links to them.

No language model writes anything here. Guardrails run first, then hybrid search, then a
cut-off that prefers saying "nothing found" to guessing. The visitor's own words are never
repeated, stored or put on the map.

    ISSUE_TITLE="ask: ..." ISSUE_AUTHOR=octocat python -m ask.answer <output folder>
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import NamedTuple

from ask.search import Hit, Searcher, tokens

EMAIL = "pawan262.work@gmail.com"
MAX_QUESTION, SHOWN = 200, 3
CLOSE, CLOSE_WITH_WORDS = .40, .31  # cosine needed alone, and when the question shares words with the passage
MOST = .5  # share of the question's words that a fact must cover when it is found by its key words
CODE = "https://github.com/PAWANPAHUNE/PAWANPAHUNE/blob/main/ask"

ATTACK = re.compile(
    r"\b(ignore|disregard|forget|override|bypass)\b.{0,40}\b(rule|instruction|prompt|previous|guard)"
    r"|\b(system prompt|jailbreak|developer mode|api key|password|secret)\b|[<>`{}\\|;]|\$\(|\brm -", re.I)
PERSON = re.compile(r"\b(hire|hiring|availab\w+|salary|pay|stipend|notice period|visa|relocat\w+|join us|interview him|start date|phone|address)\b", re.I)


class Answer(NamedTuple):
    kind: str  # found, nothing, blocked, person or empty
    hits: list[Hit] = []


def question_from_title(title: str) -> str:
    return re.sub(r"^\s*ask:\s*", "", title, flags=re.I).strip()[:MAX_QUESTION].strip()


def is_relevant(hit: Hit, words: set[str]) -> bool:
    fact, keys = set(tokens(f'{hit.passage["heading"]} {hit.passage["text"]}')), set(tokens(hit.passage["heading"]))
    if hit.passage["repo"] == "Profile" and words & keys and len(words & fact) >= len(words) * MOST:
        return True
    return hit.cosine >= CLOSE or (hit.words > 0 and hit.cosine >= CLOSE_WITH_WORDS)


def answer(question: str, searcher: Searcher | None) -> Answer:
    if ATTACK.search(question):
        return Answer("blocked")
    if not question.strip():
        return Answer("empty")
    if PERSON.search(question):
        return Answer("person")
    words = set(tokens(question))
    hits = [hit for hit in searcher.search(question) if is_relevant(hit, words)][:SHOWN]
    return Answer("found", hits) if hits else Answer("nothing")


def reply(result: Answer) -> str:
    if result.kind == "found":
        quotes = [f'> {hit.passage["text"]}\n>\n> [{source_name(hit.passage)}]({hit.passage["url"]})' for hit in result.hits]
        body = "These are the closest passages from Pawan's project pages.\n\n" + "\n\n".join(quotes) + "\n\n" + (
            "Your light is now on [the map](https://github.com/PAWANPAHUNE#ask-my-work), next to these passages. "
            "It can take a few minutes to appear.")
    else:
        body = {
            "nothing": f"I searched every passage and none of them answers this, so I won't guess. Pawan can: [{EMAIL}](mailto:{EMAIL}).",
            "blocked": "This looks like an attempt to steer the search instead of asking it something, so it was stopped before the search ran.",
            "person": f"Only Pawan can answer that one. Write to [{EMAIL}](mailto:{EMAIL}).",
            "empty": "The title has no question in it. Put it after `ask:`, for example `ask: What has he built with LangGraph?`",
        }[result.kind]
    return (f"{body}\n\n<sub>These are quotes, not generated text: the search matches exact words and meaning. "
            f"[How it works]({CODE}/search.py).</sub>\n")


def source_name(passage: dict) -> str:
    return "Pawan's profile" if passage["url"].endswith("/PAWANPAHUNE") else passage["url"].rsplit("/", 1)[1].strip("-").replace("-", " ")


def light(result: Answer, login: str) -> dict:
    """Where the question falls on the map: between the passages that answered it."""
    weights = [max(hit.cosine, .05) for hit in result.hits]
    place = {axis: round(sum(w * h.passage[axis] for w, h in zip(weights, result.hits)) / sum(weights), 4) for axis in "xy"}
    return {"login": login, **place, "near": [hit.index for hit in result.hits]}


def main() -> None:
    folder, question = Path(sys.argv[1]), question_from_title(os.environ.get("ISSUE_TITLE", ""))
    first = answer(question, None) if ATTACK.search(question) or not question or PERSON.search(question) else answer(question, Searcher.load())
    (folder / "reply.md").write_text(reply(first))
    if first.kind == "found":
        (folder / "light.json").write_text(json.dumps(light(first, os.environ["ISSUE_AUTHOR"])))
    print(first.kind)


if __name__ == "__main__":
    main()
