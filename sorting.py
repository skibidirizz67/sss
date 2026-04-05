import sqlite3
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Sequence
from collections import Counter, defaultdict

@dataclass
class Context:
    sorted_title: List(int)
    sorted_rating: List(int)
    sorted_popularity: List(int)
    sorted_year: List(int)

def sort(doc_ids, corpus, option, reverse=False):
    if option in corpus[0].keys():
        return sorted(doc_ids, key=lambda i: corpus[i][option], reverse=reverse)
    return doc_ids

#con = sqlite3.connect("movies.db")
#con.row_factory = sqlite3.Row
#cur = con.cursor()
#cur.execute("SELECT title, rating, popularity, release_year FROM movies;")
#corpus = cur.fetchall()
#
#print(sort([i for i in range(10000)], corpus, "title", True))