import math
import re
from pathlib import Path
from collections import Counter

DOCS_DIR = Path(__file__).resolve().parents[2] / "docs"


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def load_chunks() -> list[dict]:
    """Read all markdown policy docs and split into line-level chunks."""
    chunks = []
    if not DOCS_DIR.exists():
        return chunks

    for path in sorted(DOCS_DIR.glob("*.md")):
        content = path.read_text(encoding="utf-8")
        lines = [line.strip() for line in content.splitlines() if line.strip() and not line.startswith("#")]
        for i, line in enumerate(lines, start=1):
            chunks.append({
                "source": path.name,
                "section": i,
                "text": line.lstrip("- ").strip(),
                "tokens": _tokenize(f"{path.stem} {line}"),
            })
    return chunks


def retrieve_policy_context(question: str, top_k: int = 3) -> list[dict]:
    """Return top_k relevant policy chunks using TF-IDF cosine-like scoring."""
    chunks = load_chunks()
    if not chunks:
        return []

    q_tokens = _tokenize(question)
    if not q_tokens:
        return []

    # Document frequency for IDF weighting
    num_docs = len(chunks)
    df = Counter()
    for ch in chunks:
        for tok in set(ch["tokens"]):
            df[tok] += 1

    scored = []
    for ch in chunks:
        tf = Counter(ch["tokens"])
        score = 0.0
        for qt in q_tokens:
            if qt in tf:
                idf = math.log((num_docs + 1) / (df[qt] + 1)) + 1.0
                score += tf[qt] * idf
        if score > 0:
            scored.append({
                "source": ch["source"],
                "text": ch["text"],
                "score": round(score, 2),
            })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]