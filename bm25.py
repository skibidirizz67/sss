import re, math, sqlite3, random
from collections import Counter, defaultdict
from dataclasses import dataclass

@dataclass
class State:
    N = 0
    vocab = {}
    scores_index = []

state = State()

def _normalize(texts):
    normalized_texts = []
    for text in texts:
        normalized = text.lower()
        normalized = re.sub(r"[^\w\s]", " ", normalized)
        normalized = re.sub(r" +", " ", normalized)
        normalized = normalized.strip()
        normalized_texts.append(normalized)
    return normalized_texts

def _tokenize(vocab, texts, ignore_new=False):
    # in this context token is the idx of the word in the vocab
    corpus_tokens = []
    for text in texts:
        words = text.split()
        doc_tokens = []
        for word in words:
            if word not in vocab:
                if ignore_new: continue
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
    return math.log((N + 1) / df)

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
    num = (k1 + 1) * tf
    den = k1 * (1 - b + b * (dl / avgdl)) + tf
    return num / den + delta

def _build_scores_index(vocab_size, corpus_tokens, idf_array, avgdl, k1, b, delta):
    scores_index = [() for _ in range(vocab_size)]
    for doc_idx, doc_tokens in enumerate(corpus_tokens):
        dl = len(doc_tokens)
        tf_for_doc = Counter(doc_tokens)
        for token, tf in tf_for_doc.items():
            tfc = _compute_tfc(tf, dl, avgdl, k1, b, delta)
            score = idf_array[token] * tfc
            scores_index[token] = (doc_idx, score)
    return scores_index


def build_trie(tire-find):
    return value

def get_scores(query_tokens, scores_index, N):
    scores = [0 for _ in range(N)]
    for token in query_tokens:
        for doc_idx, score in scores_index[token]:
            scores[doc_idx] += score
    return scores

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

def get_top_k(query, k=10):
    query_tokens = _tokenize(state.vocab, _normalize([query]), True)[0]
    scores = get_scores(query_tokens, state.scores_index, state.N)
    k = min(k, state.N)
    return _quickselect(scores, k)

def bm25_init(corpus, k1=1.2, b=0.75, delta=0.5):
    vocab = {}
    corpus_tokens = _tokenize(vocab, _normalize(corpus))
    state.vocab = vocab

    vocab_size = len(state.vocab)
    state.N = len(corpus_tokens)
    avgdl = _get_avgdl(corpus_tokens)

    idf_array = _build_idf_array(state.N, _build_df_array(vocab_size, corpus_tokens))

    state.scores_index = _build_scores_index(vocab_size, corpus_tokens, idf_array, avgdl, k1, b, delta)
