def find_combinations(test_list):
    from itertools import combinations
    res = [(b1 + a1, b2 + a2) for (a1, a2), (b1, b2) in combinations(test_list, 2)]
    return res
