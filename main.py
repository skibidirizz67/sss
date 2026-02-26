import re, sqlite3
from collections import defaultdict

def normalize(string):
    normalized = string.lower()
    normalized = re.sub(r'[^\w\s]', '', normalized)
    normalized = re.sub(r' +', ' ', normalized)
    normalized = normalized.strip()
    normalized = " " + normalized + " "
    return normalized

def trigram_to_uint64(trigram):
    b = trigram.encode('utf-8')
    return (b[0] << 16) | (b[1] << 8) | b[2]

def tokenize(string):
    trigrams = []
    for i in range(len(string)-2):
        trigram = trigram_to_uint64(string[i:i+3])
        if trigram not in trigrams:
            trigrams.append(trigram)
    return trigrams

def build_inverted_index(titles_tokens):
    inverted_index = defaultdict(list)
    for i, tokens in enumerate(titles_tokens):
        for token in tokens:
            inverted_index[token].append(i)
    return inverted_index

def titles_to_inverted_index(titles):
    titles_tokens = []
    for title in titles:
        titles_tokens.append(tokenize(normalize(title)))
    inverted_index = build_inverted_index(titles_tokens)
    return inverted_index

def countring_sort(arr, n, maxv):
    counts = [0] * (maxv+1)
    out = [0] * n
    for i in range(n): counts[arr[i]] += 1
    for i in range(1, maxv + 1): counts[i] += counts[i-1]
    for i in range(n - 1, -1, -1):
        out[counts[arr[i]]-1] = arr[i]
        counts[arr[i]] -= 1
    return out

def countring_sort_dict(arr, keys, n, maxv):
    counts = [0] * (maxv+1)
    out = [0] * n
    for i in range(n): counts[arr[i]] += 1
    for i in range(1, maxv + 1): counts[i] += counts[i-1]
    for i in range(n - 1, -1, -1):
        out[counts[arr[i]]-1] = keys[i]
        counts[arr[i]] -= 1
    return out

def DL_distance(a, b):
    al = len(a)
    bl = len(b)
    da = {}
    d = [[0] * (bl + 2) for _ in range(al + 2)]
    maxdist = al + bl
    d[0][0] = maxdist
    for i in range(al+1):
        d[i+1][0] = maxdist
        d[i+1][1] = i
    for j in range(bl+1):
        d[0][j+1] = maxdist
        d[1][j+1] = j
    for i in range(1, al+1):
        db = 0
        for j in range(1, bl+1):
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
        da[a[i-1]] = i
    return d[al+1][bl+1]

def search(query, titles, titles_index):
    query_tokens = tokenize(normalize(query))
    counts = defaultdict(int)
    for token in query_tokens:
        for i in titles_index.get(token, []):
            counts[i] += 1
    vals = list(counts.values())
    keys = list(counts.keys())
    ranking = countring_sort_dict(vals, keys, len(vals), max(vals))
    tmp = []
    for title_id in ranking:
        tmp.append(DL_distance(normalize(query), normalize(titles[title_id])))
    tmp = countring_sort(tmp, len(tmp), max(tmp))
    return ranking

titles = ["apple lue", "blue lock", "something blue"]
titles_index = titles_to_inverted_index(titles)

query = "lock blue"
print(search(query, titles, titles_index))
