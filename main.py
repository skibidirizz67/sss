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
    normalized = text.lower().replace(" ", "")
    return [s for s in normalized.split(",") if s != ""]

def search(bm25_ctx, filters_ctx):
    query = input("Text: ")
    print("Filters")
    filters = filters_frame()
    filters["year"] = [int(x) for x in make_filter(input("Year: "))]
    filters["genre"] = make_filter(input("Genres: "))
    filters["director"] = make_filter(input("Director: "))
    filters["production_companies"] = make_filter(input("Productions: "))
    order_opt = input("Order by: ").lower().replace(" ", "")
    order = input("Order: ").lower().replace(" ", "") == "desc"

    top_k = bm25_search(bm25_ctx, query)
    filter_cnds = get_candidates(filters_ctx, filters)
    final = top_k
    if filter_cnds != filters_frame():
        final = [x for x in top_k if x[0] in filter_cnds]
    
    if order_opt != "":
        final = sort(final, corpus, order_opt, order)

    for docid, score in final:
        print(" ", corpus[docid]["title"], score)

bm25_ctx, filters_ctx = init()
corpus = DBI_get_full()
search(bm25_ctx, filters_ctx)

