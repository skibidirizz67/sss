from dataclasses import dataclass, field
from collections import defaultdict
from typing import Dict
import sqlite3
from database_interface import DBI_get_full, DBI_init

@dataclass
class FilterContext:
    genres_index: Dict = field(default_factory=lambda: defaultdict(list))
    years_index: Dict = field(default_factory=lambda: defaultdict(list))
    productions_index: Dict = field(default_factory=lambda: defaultdict(list))
    directors_index: Dict = field(default_factory=lambda: defaultdict(list))
    cast_index: Dict = field(default_factory=lambda: defaultdict(list))

@dataclass
class Ffilter:
    genres_wl: list = None
    is_broad: bool = False
    genres_bl: list = None
    years: list = None
    productions: list = None
    directors: list = None
    cast: list = None

def movies_to_fcxt(movies):
    fctx = FilterContext()
    for movie in movies:
        movie_id = movie["id"]
        for genre in movie["genres"].lower().split("|"):
            fctx.genres_index[genre].append(movie_id)
        fctx.years_index[int(movie["release_year"])].append(movie_id)
        for production in movie["production_companies"].lower().split("|"):
            fctx.productions_index[production].append(movie_id)
        fctx.directors_index[movie["director"].lower()].append(movie_id)
        for actor in movie["cast"].lower().split("|"):
            fctx.cast_index[actor].append(movie_id)
    return fctx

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

def apply_filter(fctx, row_ids, ffilter):
    retrieve_func = retrieve_posting_broad if ffilter.is_broad else retrieve_posting
    
    result = set(row_ids)
    if ffilter.genres_wl:
        genre_wl_candidates = retrieve_func(fctx.genres_index, ffilter.genres_wl)
        result &= genre_wl_candidates
    if ffilter.genres_bl:
        genre_bl_candidates = retrieve_posting_broad(fctx.genres_index, ffilter.genres_bl)
        result  -= genre_bl_candidates
    if ffilter.years:
        year_candidates = retrieve_posting_broad(fctx.years_index, ffilter.years)
        result &= year_candidates
    if ffilter.productions:
        production_candidates = retrieve_func(fctx.productions_index, ffilter.productions)
        result &= production_candidates
    if ffilter.directors:
        director_candidates = retrieve_posting_broad(fctx.directors_index, ffilter.directors)
        result &= director_candidates
    if ffilter.cast:
        cast_candidates = retrieve_posting_broad(fctx.cast_index, ffilter.cast)
        result &= cast_candidates

    return result


DBI_init()
movies = DBI_get_full()
fctx = movies_to_fcxt(movies)
ffilter = Ffilter()
ffilter.genres_wl = ["action", "adventure", "comedy"]
ffilter.years = [2015]
print(apply_filter(fctx, [i for i in range(len(movies))], ffilter))