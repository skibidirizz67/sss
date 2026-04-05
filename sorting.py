import numpy as np

def sort(movie_ids, data, is_desc=False):
    sorted_indices = np.argsort(np.array(data))
    result = [movie_ids[idx] for idx in sorted_indices]
    if is_desc:
        result.reverse()
    return result
