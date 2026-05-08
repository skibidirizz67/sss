unnamed (s)imple (s)search (s)ystem

initially built as a module for another project, but was turned into something more independent

unifinished and code is crappy. it was build for movie search, so many things are specific to movies.

# Usage

Functions from high-level search_interface are used to interact with a search system.
Example available in main.py

# Explanation

it consists of 3 stages:
 - ranking by title
 - filtering by tags
 - sorting by tags and order

and 2 pipelines: init-time and query-time.

## Title ranking

Search by title uses Okapi BM25 as a primary ranking method.
At init time, the movie title corpus is processed, each term is saved to the vocabulary and turned into numeric token.
Also, to boost productivy at query-time, scores are not calculated for each query, but score index is created, with term:document relationship pairs, and at query times, this index is used to get the final score.

This stage also handles typos. At query-time, if query contains term that is not present in the vocabulary, it is assumed the term contains a typo.
In this case system tries to find n closest terms to the invalid term. First, rough candidate list is formed using trigram search. After that candidates are ranked using DL distance. Final top k candidates are saved into 2d array.
After each invalid term is processed, 2d array query is turned into all possible queries using cartesian product. Each individual query is tested using BM25. The query with highest top-k sum score in selected as a final corrected query.

## Filtering

Filtering is pretty standard faceted search.
At init-time all movies are processed, and a list of indices is created. 
At query-time indices are used to get respective posting lists, which are then combined using set operations to form final filtered list.

# Sorting

Standard numpy is used
