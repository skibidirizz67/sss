import re, math, sqlite3
from collections import defaultdict

def normalize(string):
    normalized = string.lower()
    normalized = re.sub(r'[^\w\s]', ' ', normalized)
    normalized = re.sub(r' +', ' ', normalized)
    normalized = normalized.strip()
    return normalized

def tokenize(string):
    return string.split()

def idf(N, df):
    return math.log((N - df + 0.5) / (df + 0.5) + 1)

def build_index(corpus_terms):
    index = defaultdict(dict)
    idfs = defaultdict(int)
    corpus_lens = defaultdict(int)
    avg_dl = 0
    N = len(corpus_terms)
    for docid, terms in corpus_terms.items():
        corpus_lens[docid] = len(corpus_terms[docid])
        avg_dl += corpus_lens[docid]
        for term in terms:
            index[term][docid] = terms.count(term)
            idfs[term] = idf(N, len(index[term]))
    avg_dl /= N
    return index, idfs, corpus_lens, avg_dl

def score(idf, f, k1, b, Dl, avgDl):
    nom = f * (k1 + 1)
    denom = f + k1 * (1 - b + b * (Dl/avgDl))
    return idf * (nom/denom)

def search(query, idfs, corpus_lens, index, avg_dl):
    scores = defaultdict(float)
    for term in tokenize(normalize(query)):
        if term not in index: continue
        for docid in index[term]:
            scores[docid] += score(idfs[term], index[term].get(docid, 0), 1.2, 0.5, corpus_lens[docid], avg_dl)
    return [k for k, _ in sorted(scores.items(), key=lambda item: item[1], reverse=True)]
    
con = sqlite3.connect("movies.db")
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute("SELECT id, Title FROM movies;")
corpus = {row["id"]: row["Title"] for row in cur}
corpus_terms = {docid: tokenize(normalize(doc)) for docid, doc in corpus.items()}
index, idfs, corpus_lens, avg_dl = build_index(corpus_terms)

while True:
    for docid in search(input(), idfs, corpus_lens, index, avg_dl):
        print(" ", corpus[docid])
    print()
