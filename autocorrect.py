from collections import defaultdict

def _get_trigrams(word):
    if len(word) <= 3: return [word]
    trigrams = []
    for i in range(len(word)-2):
        trigrams.append(word[i:i+3])
    return set(trigrams)

def _build_trigram_index(vocab):
    trigram_index = defaultdict(list)
    for word, word_id in vocab.items():
        for trigram in _get_trigrams(word):
            trigram_index[trigram].append(word_id)
    return trigram_index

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

def find_correct(word, trigram_index, inverted_vocab, idf_array, t):
    word_trigrams = _get_trigrams(word)
    candidates = []
    for trigram in word_trigrams:
        candidates.extend(trigram_index[trigram])
    candidates = set(candidates)
    best = ""
    best_dist = len(word)
    best_idf = 0
    for cand in candidates:
        cand_dist = _DL_distance(word, inverted_vocab[cand], t)
        cand_idf = idf_array[cand]
        if (cand_dist < best_dist) or ((cand_dist == best_dist) and (cand_idf > best_idf)):
            best = cand
            best_dist = cand_dist
            best_idf = cand_idf
    if best_dist <= t: return inverted_vocab[best]
    return word

vocab = {"spider": 0, "man": 1, "godfather": 2, "blue": 3, "lock": 4, "z": 5, "umasume": 6}
trigram_index = _build_trigram_index(vocab)
correct = find_correct(input().split()[0], trigram_index, ["spider", "man", "godfather", "blue", "lock", "z", "umasume"], [1, 1, 2, 0, 0, 4, 1], 3)
print(correct)