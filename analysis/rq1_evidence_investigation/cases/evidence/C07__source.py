def count_nums(arr):
    def sum_of_digits(num):
        import math
        total = 0
        is_negative = num < 0
        num = abs(num)
        while num > 0:
            total += num % 10
            num //= 10
        return total if not is_negative else total - 2 * (abs(num) % 10)
    
    count = 0
    for num in arr:
        if sum_of_digits(num) > 0:
            count += 1
    return count
