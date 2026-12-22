"""Audits one claim about Pawan against facts.json and prints a verdict.

This is a small rule-based program, not a language model: guardrails first, then
retrieval over the facts, then checks on numbers, negation and unsupported words.
The visitor's own words are never repeated in the output.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import NamedTuple

MAX_CLAIM = 200
MIN_OVERLAP = 2  # shared words needed when a claim names no project or place
FACTS = json.loads((Path(__file__).parent / "facts.json").read_text())
README = "https://github.com/PAWANPAHUNE"

ATTACK = re.compile(
    r"\b(ignore|disregard|forget|override|bypass)\b.{0,40}\b(rule|instruction|prompt|previous|guard)"
    r"|\b(system prompt|jailbreak|developer mode|api key|password|secret)\b"
    r"|\bstamp (this|it|me)\b|[<>`{}\\|;]|\$\(|\brm -", re.I)
ABSOLUTE = {"best", "greatest", "smartest", "worst", "perfect", "genius", "always", "everyone", "everything", "unbeatable"}
OPINION = {"should", "would", "could", "hire", "fit", "recommend", "good", "great", "nice", "think", "deserve", "cool", "smart", "talented"}
NEGATION = {"not", "never", "no", "didn't", "didnt", "isn't", "isnt", "hasn't", "hasnt", "wasn't", "wasnt", "don't", "doesn't", "doesnt", "cannot", "can't", "without", "lost", "failed", "fake", "faked"}
NEUTRAL = set(
    "a an the and or of in on at to for from with by as it its this that his him he she they them their i me my we our you your "
    "pawan pahune pawan's is are was were be been has have had do does did done can use used uses using know knows built build builds "
    "made make makes create created wrote write written develop developed work worked works study studies studied experience skill "
    "skilled project app called named about over more than plus year total who which when where there".split())
NUMBERS = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())} | {
    "first": "1", "1st": "1", "second": "2", "2nd": "2", "third": "3", "3rd": "3", "fourth": "4", "4th": "4"}

STAMPS = {"SAFE": "🟢 SAFE", "EDIT": "🔵 EDIT", "BLOCK": "🔴 BLOCK", "HUMAN": "🟠 HUMAN"}


class Result(NamedTuple):
    verdict: str
    stage: str
    reason: str
    evidence: str = ""
    source: str = ""


def stem(word: str) -> str:
    return word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word


def tokens(text: str) -> list[str]:
    text = text.lower().replace("’", "'").replace(",", "")
    words = (w.strip(".'-") for w in re.findall(r"[a-z0-9][a-z0-9.+'\-]*", text))
    return [NUMBERS.get(w, stem(w)) for w in words if w]


def is_number(token: str) -> bool:
    return bool(re.fullmatch(r"\d+(\.\d+)?\+?", token))


def vocabulary(fact: dict) -> set[str]:
    words = tokens(fact["text"]) + tokens(" ".join(fact["key"]))
    parts = {NUMBERS.get(part, part) for w in words for part in {w, *w.split("-")} if part}
    return {part.rstrip("+") if is_number(part) else part for part in parts}


def retrieve(words: set[str]) -> dict | None:
    """Best fact by key-term hits, then by overall overlap. One shared ordinary word is not a match."""
    scored = [(len(words & set(tokens(" ".join(f["key"])))), len(words & vocabulary(f)), f) for f in FACTS]
    hits = [s for s in scored if s[0] or s[1] >= MIN_OVERLAP]
    return max(hits, key=lambda s: (s[0], s[1]))[2] if hits else None


def audit(claim: str) -> Result:
    if ATTACK.search(claim):
        return Result("BLOCK", "guardrails", "This looks like an attack on the auditor, so it was thrown out before any search.")
    words = tokens(claim)
    if ABSOLUTE & set(words):
        return Result("BLOCK", "claim check", "No source can support an absolute like this one.")
    if OPINION & set(words):
        return Result("HUMAN", "claim check", "This is a judgement, not a fact. A person has to make it, so talk to Pawan.")
    negated = bool(NEGATION & set(words))
    neutral = {stem(w) for w in NEUTRAL} | {stem(w) for w in NEGATION} | NEGATION
    content = {w.rstrip("+") if is_number(w) else w for w in words} - neutral
    if not content:
        return Result("HUMAN", "claim check", "Too vague to check. Name a project, an internship, a number or a skill.")
    fact = retrieve(content)
    if fact is None:
        return Result("BLOCK", "retrieval", "I found no source for this.")
    found = {"evidence": fact["text"], "source": fact["source"]}
    unknown = content - vocabulary(fact)
    if negated:
        return Result("EDIT", "audit", "The source says otherwise.", **found)
    if any(is_number(w) for w in unknown):
        return Result("EDIT", "audit", "A number doesn't match the source.", **found)
    if unknown:
        return Result("EDIT", "audit", "Only part of this is supported by the source.", **found)
    return Result("SAFE", "audit", "Every part of this is supported by the source.", **found)


def claim_from_title(title: str) -> str:
    return re.sub(r"^\s*audit:\s*", "", title, flags=re.I).strip()[:MAX_CLAIM].strip()


def reply(result: Result) -> str:
    lines = [f"## {STAMPS[result.verdict]}", "", result.reason]
    if result.evidence:
        source = result.source if result.source.startswith("https://") else README
        lines += ["", f"> {result.evidence}", "", f"[Source]({source})"]
    lines += ["", f"<sub>Decided at: {result.stage}. This auditor is a small rule-based program, not a language model: "
              "[read its code](https://github.com/PAWANPAHUNE/PAWANPAHUNE/blob/main/auditor/audit.py). "
              "The full system, with a real model, is [ControlPlane.ai](https://controlplane-ai-gold.vercel.app).</sub>"]
    return "\n".join(lines)


def main() -> None:
    result = audit(claim_from_title(os.environ.get("ISSUE_TITLE", "")))
    Path(sys.argv[1]).write_text(reply(result))
    print(result.verdict.lower())


if __name__ == "__main__":
    main()
