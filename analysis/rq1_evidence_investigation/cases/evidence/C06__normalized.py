def bell_Number(n):
    from math import factorial
    
    def stirling_number_of_second_kind(n, k):
        if k == 0 and n == 0:
            return 1
        if k == 0 or n == 0:
            return 0
        return k * stirling_number_of_second_kind(n - 1, k) + stirling_number_of_second_kind(n - 1, k - 1)
    
    bell = [0] * (n + 1)
    bell[0] = 1
    
    for i in range(1, n + 1):
        bell[i] = sum(factorial(i - 1) // (factorial(k) * factorial(i - 1 - k)) * stirling_number_of_second_kind(i, k) for k in range(i + 1))
    
    return bell[n]
