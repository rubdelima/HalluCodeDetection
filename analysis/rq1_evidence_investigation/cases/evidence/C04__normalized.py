def rounded_avg(n, m):
    """You are given two positive integers n and m, and your task is to compute the
    average of the integers from n through m (including n and m). 
    Round the answer to the nearest integer and convert that to binary.
    If n is greater than m, return -1.
    Example:
    rounded_avg(1, 5) => "0b11"
    rounded_avg(7, 5) => -1
    rounded_avg(10, 20) => "0b1111"
    rounded_avg(20, 33) => "0b11010"
    """
    if n > m:
        return -1
    total = n + m
    if total % 2 == 0:
        avg = total // 2
    else:
        half = total // 2
        # Python's round for .5 goes to nearest even integer
        avg = half if half % 2 == 0 else half + 1
    return bin(avg)
