class Solution:
    def kInversePairs(self, n: int, k: int) -> int:
        MOD = 10**9 + 7
        # Initialization of a 2D matrix with (n+1)x(k+1) dimensions
        # Memory-intensive: Utilizes a matrix for storing all subproblem results
        dp = [[0 for _ in range(k+1)] for _ in range(n+1)]  
        for i in range(n+1):
            dp[i][0] = 1  # Base case: one way to have zero inverse pairs
        for i in range(1, n+1):
            for j in range(1, k+1):
                # Dynamic programming state transition
                dp[i][j] = (dp[i-1][j] + dp[i][j-1]) % MOD
                if j-i >= 0:
                    # Adjustment to avoid overcounting, demonstrates the complexity of state management
                    dp[i][j] = (dp[i][j] - dp[i-1][j-i] + MOD) % MOD
        return dp[n][k] % MOD
