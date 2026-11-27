def generate_integers(a, b):
    result = []
    start = min(a, b)
    end = max(a, b)
    for num in range(start, end + 1):
        for digit in str(num):
            d = int(digit)
            if d % 2 == 0:
                if d not in result:
                    result.append(d)
    result.sort()
    return result
