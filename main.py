from database_interface import DBI_init, DBI_get_full, DBI_get_col, DBI_close
from bm25 import bm25_init, bm25_search
from filters import filters_init, filters_frame, get_candidates
from sorting import sort

def init():
    DBI_init()
    titles = DBI_get_col("title")
    bm25_ctx = bm25_init(titles)
    corpus = DBI_get_full()
    filters_ctx = filters_init(corpus)
    return bm25_ctx, filters_ctx

def make_filter(text):
    normalized = text.lower()
    return [s for s in normalized.split(",") if s != ""]

def search(bm25_ctx, filters_ctx):
    query = input("Text: ")
    print("Filters")
    filters = filters_frame()
    filters["year"] = [int(x) for x in make_filter(input("Year: ").replace(" ", ""))]
    filters["genre"] = [x.capitalize() for x in make_filter(input("Genres: ").replace(" ", ""))]
    filters["director"] = [input("Director: ")]
    filters["production_companies"] = make_filter(input("Productions: "))
    order_opt = input("Order by: ").lower().replace(" ", "")
    order = input("Order: ").lower().replace(" ", "") == "desc"

    top_k = [idx for idx, _ in bm25_search(bm25_ctx, query)]
    filter_cnds = get_candidates(filters_ctx, filters)
    
    if len(top_k) > 0 and top_k[0] > 0:
        final = [x for x in top_k if x in filter_cnds]
    else:
        final = filter_cnds

    final = list(sort(final, corpus, order_opt, order))

    for docid in final[:10]:
        print(" ", corpus[docid]["title"])

bm25_ctx, filters_ctx = init()
corpus = DBI_get_full()
search(bm25_ctx, filters_ctx)

