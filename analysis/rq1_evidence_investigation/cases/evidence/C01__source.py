return tuple([x for x in s if x not in c])


def is_palindrome(s):
    return s == s[::-1]


def reverse_delete(s, c):
    result = ''.join([x for x in s if x not in c])
    is_pal = result == result[::-1]
    return (result, is_pal)
