class Solution:
    def kInversePairs(self, n: int, k: int) -> int:
        mod = 10**9 + 7
        # f array represents current count of inverse pairs at index k
        # Space optimization: Only one array of size k+1 is used
        f = [1] + [0] * k  
        # s is a prefix sum array to optimize the range sum calculation
        # Efficient rolling sum reduces space complexity from O(n*k) to O(k)
        s = [0] * (k + 2)  
        for i in range(1, n + 1):
            for j in range(1, k + 1):
                # Utilizing prefix sum to calculate range sums efficiently
                f[j] = (s[j + 1] - s[max(0, j - (i - 1))]) % mod
            for j in range(1, k + 2):
                # Update prefix sums after each iteration
                s[j] = (s[j - 1] + f[j - 1]) % mod
        return f[k]
