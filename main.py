from DBI import DBI_init, get_full, get_column, DBI_close
from search_interface import SI_init, search, SearchQuery

DBI_init()
movies = get_full()

SI_init()

query = SearchQuery()
query.query = "the godfahte"
query.sort_option = "relevance"
query.is_desc = True
result = search(query)

def print_movies(movie_ids):
    for mid in movie_ids:
        print(movies[mid]["title"], movies[mid]["rating"], movies[mid]["genres"])

print_movies(result[0:10])