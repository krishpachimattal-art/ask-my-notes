"""Find the parts of your notes that answer a question, and build an AI prompt.

Usage: python3 ask_my_notes.py my_notes_folder "When is the biology test?"
"""
import argparse
import math
import re
from collections import Counter
from pathlib import Path

COMMON = set("a an and are as at be by do does for from how i in is it my of on "
             "or that the to was were what when where which who why with".split())


def words_in(text):
    return [w for w in re.findall(r"\w+", text.lower()) if w not in COMMON]


def load(folder):
    """Split every .txt and .md file into paragraphs."""
    passages = []
    for path in sorted(Path(folder).rglob("*")):
        if path.is_file() and path.suffix.lower() in {".txt", ".md"}:
            text = path.read_text(encoding="utf-8", errors="replace")
            for paragraph in re.split(r"\n\s*\n", text):
                if words_in(paragraph):
                    name = path.relative_to(folder).as_posix()
                    passages.append((name, paragraph.strip()))
    return passages


def search(passages, question, limit=3):
    """Rank passages with BM25, a standard search formula."""
    documents = [Counter(words_in(text)) for _, text in passages]
    if not documents:
        return []
    average = sum(sum(d.values()) for d in documents) / len(documents)
    scores = [0.0] * len(documents)
    for word in set(words_in(question)):
        containing = sum(word in d for d in documents)
        # Rare words say more about a passage than frequent ones.
        rarity = math.log(1 + (len(documents) - containing + 0.5) / (containing + 0.5))
        for i, document in enumerate(documents):
            count = document[word]
            length = 0.25 + 0.75 * sum(document.values()) / average
            scores[i] += rarity * count * 2.5 / (count + 1.5 * length)
    ranked = sorted(range(len(scores)), key=lambda i: -scores[i])
    return [passages[i] for i in ranked[:limit] if scores[i] > 0]


def build_prompt(question, results):
    notes = "\n\n".join(f"[{i}] From {name}:\n{text}"
                        for i, (name, text) in enumerate(results, 1))
    return ("Answer the question using only the notes below. Cite the note number "
            "for each fact. If the notes don't contain the answer, say so.\n\n"
            f"Notes:\n\n{notes}\n\nQuestion: {question}")


def main():
    parser = argparse.ArgumentParser(description="Search your notes for an answer.")
    parser.add_argument("folder")
    parser.add_argument("question")
    parser.add_argument("--limit", type=int, default=3, help="passages to include")
    args = parser.parse_args()
    if not Path(args.folder).is_dir():
        parser.error(f"folder not found: {args.folder}")
    results = search(load(args.folder), args.question, args.limit)
    if results:
        print(build_prompt(args.question, results))
    else:
        print("Nothing in your notes matches that question.")


if __name__ == "__main__":
    main()
