import sqlite3
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Sequence
from collections import Counter, defaultdict

@dataclass
class Context:
    N: int = 0
    release_year_index: Dict(int, List(int)) = field(default_factory=dict)
    genre_index: Dict(str, List(int)) = field(default_factory=dict)
    director_index: Dict(str, List(int)) = field(default_factory=dict)
    production_company_index: Dict(str, List(int)) = field(default_factory=dict)

def build_index_from_column(column):
    index = defaultdict(list)
    for doc_id, val in enumerate(column):
        index[val].append(doc_id)
    return index

def build_index_from_list_column(column, separator="|"):
    index = defaultdict(list)
    for doc_id, vals in enumerate(column):
        for val in vals.split(separator):
            index[val].append(doc_id)
    return index

def filters_init(corpus):
    ctx = Context()
    ctx.N = len(corpus)

    release_year_column = [doc["release_year"] for doc in corpus]
    ctx.release_year_index = build_index_from_column(release_year_column)
    
    genres_column = [doc["genres"] for doc in corpus]
    ctx.genre_index = build_index_from_list_column(genres_column)

    director_column = [doc["director"] for doc in corpus]
    ctx.director_index = build_index_from_column(director_column)

    production_companies_column = [doc["production_companies"] for doc in corpus]
    ctx.production_company_index = build_index_from_list_column(production_companies_column)

    return ctx

def filters_frame():
    return {"year": [], "genre": [], "director": [], "company": []}

def get_candidates(ctx, filters):
    result = set(i for i in range(ctx.N))
    year_cands = set()
    for year in filters["year"]:
        year_cands |= set(ctx.release_year_index[year])
    if len(year_cands) > 0: result &= year_cands
    for genre in filters["genre"]:
        result &= set(ctx.genre_index[genre])
    director_cands = set()
    for director in filters["director"]:
        director_cands |= set(ctx.director_index[director])
    if len(director_cands) > 0: result &= director_cands
    for company in filters["company"]:
        result &= set(ctx.production_company_index[company])
    return result

con = sqlite3.connect("movies.db")
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute("SELECT release_year, genres, director, production_companies FROM movies;")
corpus = cur.fetchall()

#ctx = filters_init(corpus)
#filters = {"year": [], "genre": [], "director": [], "company": []}
#filters["year"] = [int(v) for v in input().split(",")]
#filters["genre"] = [s for s in input().split(",") if s != ""]
#print(get_candidates(ctx, filters))
