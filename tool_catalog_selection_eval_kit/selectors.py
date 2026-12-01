"""Baseline selectors: exact-name, token-overlap, BM25 (stdlib)."""
import math, re
from collections import Counter
def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())
def _rank(scores):
    return [name for name,_ in sorted(scores, key=lambda x: -x[1])]
class ExactNameSelector:
    name="exact_name"
    def rank(self, query, catalog):
        qt=set(tokens(query)); scores=[]
        for t in catalog:
            nt=tokens(t["name"].replace("_"," "))
            scores.append((t["name"], sum(1 for w in nt if w in qt)))
        return _rank(scores)
class TokenOverlapSelector:
    name="token_overlap"
    def rank(self, query, catalog):
        qt=set(tokens(query)); scores=[]
        for t in catalog:
            dt=set(tokens(t["name"].replace("_"," ")+" "+t["description"]))
            inter=len(qt & dt); union=len(qt | dt) or 1
            scores.append((t["name"], inter/union))
        return _rank(scores)
class BM25Selector:
    name="bm25"
    def rank(self, query, catalog, k1=1.5, b=0.75):
        docs=[Counter(tokens(t["name"].replace("_"," ")+" "+t["description"])) for t in catalog]
        N=len(docs); avgdl=sum(sum(d.values()) for d in docs)/N if N else 0
        df=Counter()
        for d in docs:
            for w in d: df[w]+=1
        qt=tokens(query); scores=[]
        for t,d in zip(catalog,docs):
            dl=sum(d.values()); s=0.0
            for w in qt:
                if w not in d: continue
                idf=math.log(1+(N-df[w]+0.5)/(df[w]+0.5))
                tf=d[w]
                s+=idf*(tf*(k1+1))/(tf+k1*(1-b+b*dl/avgdl)) if avgdl else 0
            scores.append((t["name"], s))
        return _rank(scores)
def all_selectors():
    return [ExactNameSelector(), TokenOverlapSelector(), BM25Selector()]
