# Ask my work

Someone opens an issue titled `ask: <question>`. [The workflow](../.github/workflows/ask.yml) replies with the closest passages from Pawan's project pages and adds the visitor's light to the map on the profile.

- `search.py`: hybrid search. BM25 for exact words, MiniLM embeddings for meaning, joined with reciprocal rank fusion.
- `answer.py`: guardrails, the cut-off for "nothing found", and the reply. No language model writes anything, and the visitor's words are never repeated or stored.
- `lightmap.py`: draws the map. `lights.json` holds the visitors' GitHub names and positions. Delete a line and run `python -m ask.lightmap` to remove someone.
- `build.py`: rebuilds `passages.json` and `vectors.npy` from the READMEs and `facts.json`.

```bash
pip install --require-hashes -r ask/requirements.txt   # Linux, Python 3.12
ISSUE_TITLE="ask: What has he built with LangGraph?" ISSUE_AUTHOR=octocat python -m ask.answer .
python -m unittest discover -s ask/tests -t .
```
