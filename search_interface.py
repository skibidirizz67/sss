from dataclasses import dataclass, field

from bm25 import bm25_init, bm25_search
from filtering import movies_to_fctx, apply_filter, compose_mfilter
from sorting import get_sort_data, sort
from DBI import get_full, get_column

@dataclass
class SearchQuery:
    query: str = None
    genres_wl: list = None
    is_broad: bool = False
    genres_bl: list = None
    years: list = None
    productions: list = None
    directors: list = None
    cast: list = None
    sort_option: str = None
    is_desc: bool = False

bm25_ctx = None
fctx = None
N = None
k = None
movies = None
default_candidates = None

def SI_init(k_=10):
    global bm25_ctx, fctx, N, default_candidates, k, movies

    movies = get_full()
    k = k_

    titles = get_column("title")
    bm25_ctx = bm25_init(titles)
    fctx = movies_to_fctx(movies)
    N = len(movies)
    default_candidates = [i for i in range(1, N)]

def search(query):
    candidates, relevance = None, None
    if query.query and len(query.query) > 0:
        candidates, relevance = bm25_search(bm25_ctx, query.query, k)
        rel_dict = {candidates[i]: relevance[i] for i in range(len(candidates))}
    else:
        candidates = default_candidates

    #mfilter = compose_mfilter(
    #    query.genres_wl,
    #    query.is_broad,
    #    query.genres_bl,
    #    query.years,
    #    query.productions,
    #    query.directors,
    #    query.cast
    #)
    #candidates = apply_filter(fctx, candidates, mfilter)

    if query.sort_option:
        if query.sort_option == "relevance":
            if relevance:
                relevance = [rel_dict[cand_id] for cand_id in candidates]
                candidates = sort(candidates, relevance, query.is_desc)
        else:
            sort_data = get_sort_data(candidates, query.sort_option, movies)
            candidates = sort(candidates, sort_data, query.is_desc)
    
    return candidates
