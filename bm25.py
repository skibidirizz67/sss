import re, math, sqlite3, random, itertools
from collections import Counter, defaultdict
from dataclasses import dataclass

@dataclass
class Context:
    N = 0
    vocab = {}
    inv_vocab = []
    vocab_trig_index = {}
    scores_index = []

def _quickselect(arr, k):
    vals = arr[:]
    target = k - 1
    def partition(l, r, pi):
        pv = vals[pi]
        vals[pi], vals[r] = vals[r], vals[pi]
        store = l
        for i in range(l, r):
            if vals[i] > pv:
                vals[store], vals[i] = vals[i], vals[store]
                store += 1
        vals[store], vals[r] = vals[r], vals[store]
        return store
    l, r = 0, len(arr) - 1
    while True:
        if l == r:
            threshold = vals[l]
            break
        pi = random.randint(l, r)
        pos = partition(l, r, pi)
        if pos == target:
            threshold = vals[pos]
            break
        elif pos < target:
            l = pos + 1
        else:
            r = pos - 1
    greater = [i for i, v in enumerate(arr) if v > threshold]
    equal = []
    if threshold > 0:
        equal = [i for i, v in enumerate(arr) if v == threshold]
    chosen = greater + equal[:max(0, k - len(greater))]
    return sorted(((i, arr[i]) for i in chosen), key=lambda a: a[1], reverse=True)

def _normalize(texts):
    single = type(texts) == str
    if single: texts = [texts]
    normalized_texts = []
    for text in texts:
        normalized = text.lower()
        normalized = re.sub(r"[^\w\s]", " ", normalized)
        normalized = re.sub(r" +", " ", normalized)
        normalized = normalized.strip()
        normalized_texts.append(normalized)
    return normalized_texts[0] if single else normalized_texts

def _get_trigrams(text):
    if len(text) <= 3: return [text]
    trigrams = []
    for i in range(len(text)-2):
        trigrams.append(text[i:i+3])
    return set(trigrams)

def _DL_distance(a, b, t):
    n = len(a)
    m = len(b)
    if abs(m-n) > t: return t+1
    da = {}
    d = [[0] * (m + 2) for _ in range(n + 2)]
    maxdist = n + m
    d[0][0] = maxdist
    for i in range(n+1):
        d[i+1][0] = maxdist
        d[i+1][1] = i
    for j in range(m+1):
        d[0][j+1] = maxdist
        d[1][j+1] = j
    for i in range(1, n+1):
        db = 0
        for j in range(1, m+1):
            k = da.get(b[j-1], 0)
            l = db
            if a[i-1] == b[j-1]:
                cost = 0
                db = j
            else: cost = 1
            d[i+1][j+1] = min([d[i  ][j] + cost,
                               d[i+1][j] + 1,
                               d[i][j+1] + 1,
                               d[k  ][l] + (i-k-1) + cost + (j-l-1)])
            if min(d[i+1]) > t: return t+1
        da[a[i-1]] = i
    return d[n+1][m+1]

def _build_vocab_trig_index(vocab):
    vocab_trig_index = defaultdict(list)
    for term, term_id in vocab.items():
        for trigram in _get_trigrams(term):
            vocab_trig_index[trigram].append(term_id)
    return vocab_trig_index

def _print_tokens(ctx, tokens):
    for token in tokens: print(ctx.inv_vocab[token], end=" ")
    print()

def _find_closest(ctx, word, t=0.3, k=15):
    tokens = []
    dists = []
    for trigram in _get_trigrams(word):
        for token in ctx.vocab_trig_index[trigram]:
            if token in tokens: continue
            l = len(ctx.inv_vocab[token])
            t_real = round(l * t)
            dist = _DL_distance(word, ctx.inv_vocab[token], t_real)
            if dist <= t_real:
                tokens.append(token)
                dists.append(dist / l)
    if len(dists) == 0: return []
    top_k = _quickselect(dists, min(k, len(dists)))
    return [tokens[token] for token, _ in top_k]

def _tokenize_query(ctx, query):
    tokens = []
    for word in set(query.split()):
        if word not in ctx.vocab:
            closest_tokens = _find_closest(ctx, word)
            if len(closest_tokens) > 0: tokens.append(closest_tokens)
        else:
            tokens.append([ctx.vocab[word]])
    return tokens

def _tokenize_corpus(vocab, corpus):
    corpus_tokens = []
    for doc in corpus:
        doc_tokens = []
        for word in doc.split():
            if word not in vocab:
                vocab[word] = len(vocab)
            doc_tokens.append(vocab[word])
        corpus_tokens.append(doc_tokens)
    return corpus_tokens

def _build_df_array(vocab_size, corpus_tokens):
    df_array = [0 for _ in range(vocab_size)]
    for doc_tokens in corpus_tokens:
        for token in set(doc_tokens):
            df_array[token] += 1
    return df_array

def _compute_idf(N, df):
    return math.log(1 + (N - df + 0.5) / (df + 0.5))

def _build_idf_array(N, df_array):
    idf_array = []
    for df in df_array:
        idf_array.append(_compute_idf(N, df))
    return idf_array

def _get_avgdl(corpus_tokens):
    avgdl = 0
    for doc_tokens in corpus_tokens:
        avgdl += len(doc_tokens)
    avgdl /= len(corpus_tokens)
    return avgdl

def _compute_tfc(tf, dl, avgdl, k1, b, delta):
    num = tf
    den = k1 * (1 - b + b * (dl / avgdl)) + tf
    return num / den + delta

def _build_scores_index(vocab_size, corpus_tokens, idf_array, avgdl, k1, b, delta):
    scores_index = [[] for _ in range(vocab_size)]
    for doc_idx, doc_tokens in enumerate(corpus_tokens):
        dl = len(doc_tokens)
        tf_for_doc = Counter(doc_tokens)
        for token, tf in tf_for_doc.items():
            tfc = _compute_tfc(tf, dl, avgdl, k1, b, delta)
            score = idf_array[token] * tfc
            scores_index[token].append((doc_idx, score))
    return scores_index

def get_scores(query_tokens, scores_index, N):
    scores = [0 for _ in range(N)]
    for token in query_tokens:
        for doc_idx, score in scores_index[token]:
            scores[doc_idx] += score
    return scores

def _expand_query(query_tokens):
    return reversed(list(itertools.product(*query_tokens)))

def search(ctx, query, k=10):
    query_tokens = _tokenize_query(ctx, _normalize(query))
    if len(query_tokens) == 0: return []
    best = [(0, 0)]
    for query in _expand_query(query_tokens):
        scores = get_scores(query, ctx.scores_index, ctx.N)
        top_k = _quickselect(scores, min(k, ctx.N))
        if top_k[0][1] > best[0][1]:
            best = top_k
    return best

def bm25_init(corpus, k1=1.2, b=0.75, delta=0.5):
    ctx = Context()

    corpus_tokens = _tokenize_corpus(ctx.vocab, _normalize(corpus))
    ctx.N = len(corpus_tokens)
    ctx.inv_vocab = [word for word, _ in ctx.vocab.items()]
    ctx.vocab_trig_index = _build_vocab_trig_index(ctx.vocab)

    vocab_size = len(ctx.vocab)
    idf_array = _build_idf_array(ctx.N, _build_df_array(vocab_size, corpus_tokens))
    avgdl = _get_avgdl(corpus_tokens)
    ctx.scores_index = _build_scores_index(vocab_size, corpus_tokens, idf_array, avgdl, k1, b, delta)

    return ctx

con = sqlite3.connect("movies.db")
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute("SELECT Title FROM movies;")
corpus = [row["Title"] for row in cur]

ctx = bm25_init(corpus)
while True:
    query = input()
    top_k = search(ctx, query)
    for docid, score in top_k:
        print(" ", corpus[docid], score)
    print()
