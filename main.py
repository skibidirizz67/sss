from DBI import DBI_init, get_full, get_column, DBI_close
from bm25 import bm25_init, bm25_search
from filtering import movies_to_fctx, apply_filter, MovieFilter
from sorting import sort

def init():
    DBI_init()
    titles = get_column("title")
    bm25_ctx = bm25_init(titles)
    movies = get_full()
    fctx = movies_to_fctx(movies)
    return bm25_ctx, fctx

bm25_ctx, fctx = init()

movies = get_full()
candidates, relevance = bm25_search(bm25_ctx, "pulp fiction")

mfilter = MovieFilter()
#mfilter.genres_wl = ["action", "comedy"]
#mfilter.years = [2010]

#candidates = apply_filter(fctx, candidates, mfilter)

#data = [movies[mid]["re"] for mid in candidates]
candidates = sort(list(candidates), relevance, True)

for cand_id in candidates[:10]:
    movie = movies[cand_id]
    print(movie["title"])

