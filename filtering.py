from dataclasses import dataclass, field
from collections import defaultdict
from typing import Dict

@dataclass
class FilterContext:
    genres_index: Dict = field(default_factory=lambda: defaultdict(list))
    years_index: Dict = field(default_factory=lambda: defaultdict(list))
    productions_index: Dict = field(default_factory=lambda: defaultdict(list))
    directors_index: Dict = field(default_factory=lambda: defaultdict(list))
    cast_index: Dict = field(default_factory=lambda: defaultdict(list))

@dataclass
class MovieFilter:
    genres_wl: list = None
    is_broad: bool = False
    genres_bl: list = None
    years: list = None
    productions: list = None
    directors: list = None
    cast: list = None

def movies_to_fctx(movies, separator="|"):
    fctx = FilterContext()
    for key, movie in movies.items():
        movie_id = movie["id"]
        for genre in movie["genres"].lower().split(separator):
            fctx.genres_index[genre].append(movie_id)
        fctx.years_index[int(movie["release_year"])].append(movie_id)
        for production in movie["production_companies"].lower().split(separator):
            fctx.productions_index[production].append(movie_id)
        fctx.directors_index[movie["director"].lower()].append(movie_id)
        for actor in movie["cast"].lower().split(separator):
            fctx.cast_index[actor].append(movie_id)
    return fctx

def compose_mfilter(genres_wl, is_broad, genres_bl, years, productions, directors, cast):
    return MovieFilter(genres_wl, is_broad, genres_bl, years, productions, directors, cast)

def retrieve_posting(index, tags):
    result = set(index[tags[0]])
    for tag in tags[1:]:
        result &= set(index[tag])
    return result

def retrieve_posting_broad(index, tags):
    result = set()
    for tag in tags:
        result |= set(index[tag])
    return result

def apply_filter(fctx, row_ids, mfilter):
    retrieve_func = retrieve_posting_broad if mfilter.is_broad else retrieve_posting
    
    result = set(row_ids)
    if mfilter.genres_wl:
        genre_wl_candidates = retrieve_func(fctx.genres_index, mfilter.genres_wl)
        result &= genre_wl_candidates
    if mfilter.genres_bl:
        genre_bl_candidates = retrieve_posting_broad(fctx.genres_index, mfilter.genres_bl)
        result  -= genre_bl_candidates
    if mfilter.years:
        year_candidates = retrieve_posting_broad(fctx.years_index, mfilter.years)
        result &= year_candidates
    if mfilter.productions:
        production_candidates = retrieve_func(fctx.productions_index, mfilter.productions)
        result &= production_candidates
    if mfilter.directors:
        director_candidates = retrieve_posting_broad(fctx.directors_index, mfilter.directors)
        result &= director_candidates
    if mfilter.cast:
        cast_candidates = retrieve_posting_broad(fctx.cast_index, mfilter.cast)
        result &= cast_candidates

    return list(result)
