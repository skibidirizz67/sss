import numpy as np

def get_sort_data(movie_ids, sort_option, movies):
    return [movies[mid][sort_option] for mid in movie_ids]

def sort(movie_ids, sort_data, is_desc=False):
    sorted_indices = np.argsort(np.array(sort_data))
    result = [movie_ids[idx] for idx in sorted_indices]
    if is_desc:
        result.reverse()
    return result
