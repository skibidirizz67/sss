import re

def normalize(string):
    normalized = string.lower()
    normalized = re.sub(r'[^\w\s]', '', normalized)
    normalized = re.sub(r' +', ' ', normalized)
    normalized = normalized.strip()
    normalized = " " + normalized + " "
    return normalized

def trigram_to_uint32(trigram):
    b = trigram.encode('latin1')
    return (b[0] << 16) | (b[1] << 8) | b[2]

def tokenize(string):
    trigrams = []
    for i in range(len(string)-2):
        trigrams.append(trigram_to_uint32(string[i:i+3]))
    return trigrams

def build_inverted_index(titles_tokens):
    inverted_index = {}
    for i, tokens in enumerate(titles_tokens):
        for token in tokens:
            if not inverted_index.get(token):
                inverted_index[token] = []
            inverted_index[token].append(i)
    return inverted_index

def titles_to_inverted_index(titles):
    titles_tokens = []
    for title in titles:
        titles_tokens.append(tokenize(normalize(title)))
    inverted_index = build_inverted_index(titles_tokens)
    return inverted_index

def search(query, titles_index, titles_count):
    query_tokens = tokenize(normalize(query))
    counts = [0] * titles_count
    for token in query_tokens:
        for i in titles_index.get(token, []):
            counts[i] += 1
    query_tokens_count = len(query_tokens)
    scores = []
    for count in counts:
        scores.append(count / query_tokens_count)
    return scores

titles = ["A Silent Voice", "Chainsaw Man: Reze Arc", "Grand Blue", "Blue Lock"]
# titles_index = titles_to_inverted_index(titles)
titles_index = {2122016: [0], 6365299: [0], 2126697: [0], 7563628: [0], 6909029: [0], 7103854: [0], 6647412: [0], 7238688: [0], 7610486: [0], 2127471: [0], 7761769: [0], 7301475: [0], 6906725: [0], 6513952: [0], 2122600: [1], 6514785: [1], 6840681: [1], 6383982: [1], 6909555: [1], 7238497: [1], 7561591: [1], 6387488: [1], 7807085: [1], 2125153: [1], 7168366: [1], 6385184: [1], 7217266: [1], 2126437: [1], 7497082: [1], 6650469: [1], 8021280: [1], 6627425: [1], 2122098: [1], 6386275: [1], 7496480: [1], 2123634: [2], 6779489: [2], 7496046: [2], 6385252: [2], 7234592: [2], 6561890: [2], 2122348: [2, 3], 6450293: [2, 3], 7107941: [2, 3], 7693600: [2, 3], 6627436: [3], 2124911: [3], 7106403: [3], 7299947: [3], 6515488: [3]}

query = "lpck blue"
print(search(query, titles_index, len(titles)))
