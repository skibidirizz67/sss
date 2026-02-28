import re, sqlite3, math
from collections import defaultdict

def normalize(string):
    normalized = string.lower()
    normalized = re.sub(r'[^\w\s]', '', normalized)
    normalized = re.sub(r' +', ' ', normalized)
    normalized = normalized.strip()
    return normalized

def tokenize(string):
    return string.split()

def build_index(corpus):
    index = defaultdict(dict)
    for docid, terms in corpus.items():
        for term in terms:
            index[term][docid] = terms.count(term)
    return index

def score(N, df, f, k1, b, Dl, avgDl):
    idf = math.log((N - df + 0.5) / (df + 0.5) + 1)
    nom = f * (k1 + 1)
    denom = f + k1 * (1 - b + b * (Dl/avgDl))
    return idf * (nom/denom)

def search(query, corpus, index, avgDl):
    scores = defaultdict(float)
    for term in tokenize(normalize(query)):
        if term not in index: continue
        for docid in index[term]:
            scores[docid] += score(len(corpus), len(index[term]), index[term].get(docid, 0), 1.2, 0.5, len(corpus[docid]), avgDl)
    return [k for k, _ in sorted(scores.items(), key=lambda item: item[1], reverse=True)]
    
con = sqlite3.connect("movies.db")
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute("SELECT id, Title FROM movies;")
corpus = {row["id"]: row["Title"] for row in cur}
corpus_norm = {docid: tokenize(normalize(doc)) for docid, doc in corpus.items()}
index = build_index(corpus_norm)

while True:
    for docid in search(input(), corpus_norm, index, 3)[0:10]:
        print(" ", corpus[docid])
    print()
