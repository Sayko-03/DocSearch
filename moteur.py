from pathlib import Path
import re, math, unicodedata
from collections import Counter, defaultdict

STOP = set("le la les un une des de du et en a au aux est sont pour par dans sur avec ce ces qui que se il elle leur leurs plus".split())
def tokens(text):
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return [w for w in re.findall(r"[a-z0-9]+", text) if w not in STOP]

def load():
    return {p.stem: p.read_text(encoding="utf-8").strip() for p in sorted((Path(__file__).parent / "corpus").glob("*.txt"))}

class Engine:
    def __init__(self, docs):
        self.docs = docs
        self.counts = {k: Counter(tokens(v)) for k,v in docs.items()}
        self.index = defaultdict(set)
        for k, counts in self.counts.items():
            for word in counts:
                self.index[word].add(k)
        self.idf = {w: math.log((1+len(docs))/(1+len(ids)))+1 for w,ids in self.index.items()}
        self.vectors = {k:self.vector(c) for k,c in self.counts.items()}
    def vector(self, counts):
        return {w:n*self.idf[w] for w,n in counts.items() if w in self.idf}
    def search(self, query, mode):
        words = tokens(query)
        if not words:
            return []
        sets = [self.index.get(w,set()) for w in words]
        if mode == "Boolean AND":
            return [(k,None) for k in sorted(set.intersection(*map(set,sets)))]
        if mode == "Boolean OR":
            return [(k,None) for k in sorted(set.union(*map(set,sets)), key=lambda k:(-sum(k in s for s in sets),k))]
        q = self.vector(Counter(words))
        norm = lambda v: math.sqrt(sum(x*x for x in v.values()))
        results = []
        for k,v in self.vectors.items():
            den = norm(q)*norm(v)
            score = sum(x*v.get(w,0) for w,x in q.items())/den if den else 0
            if score > 0:
                results.append((k,score))
        return sorted(results,key=lambda x:(-x[1],x[0]))
