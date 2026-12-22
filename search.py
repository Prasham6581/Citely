"""Local, extractive search. Results are passages, never generated answers."""
import math
import re
from collections import Counter

STOP = set("""a an the to is are be was as it its for from in with at on by of or
              how what where can could would does do did when why which who
              i my we you if and not about explain describe tell me this that
              use used using has have into there between""".split())


def terms(text):
    return [w for w in re.findall(r"[^\W_]+", text.casefold()) if w not in STOP]


def passages(pages, size=85, overlap=20):
    if size <= overlap or overlap < 0:
        raise ValueError("Overlap must be smaller than the passage size.")
    for page, text in enumerate(pages, 1):
        words = text.split()
        for start in range(0, len(words), size - overlap):
            excerpt = " ".join(words[start:start + size])
            yield page, excerpt, Counter(terms(excerpt))
            if start + size >= len(words):
                break


class Index:
    def __init__(self, pages, size=85, overlap=20):
        self.docs = list(passages(pages, size, overlap))
        self.df = Counter()
        total = 0
        for _, _, freq in self.docs:
            self.df.update(freq.keys())
            total += sum(freq.values())
        self.average = total / max(len(self.docs), 1) or 1

    def rank(self, question, method="bm25", threshold=0.5):
        query = sorted(set(terms(question)))
        if not query:
            return []
        hits = []
        for page, excerpt, freq in self.docs:
            matched = [word for word in query if word in freq]
            if not matched or len(matched) / len(query) < threshold:
                continue
            if method == "overlap":
                score = len(matched)
            else:
                # BM25 discounts common terms and repeated occurrences.
                length = sum(freq.values())
                norm = 1.5 * (0.25 + 0.75 * length / self.average)
                score = 0.0
                for word in matched:
                    weight = math.log(1 + (len(self.docs) - self.df[word] + 0.5)
                                      / (self.df[word] + 0.5))
                    count = freq[word]
                    score += weight * count * 2.5 / (count + norm)
            hits.append(dict(page=page, excerpt=excerpt, matched=matched, score=score))
        # Keep only the strongest excerpt per page, with stable ties.
        ranked = []
        seen = set()
        for hit in sorted(hits, key=lambda x: -x["score"]):
            if hit["page"] not in seen:
                ranked.append(hit)
                seen.add(hit["page"])
            if len(ranked) == 3:
                break
        return ranked
