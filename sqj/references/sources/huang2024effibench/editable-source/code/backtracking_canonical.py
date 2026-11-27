class Solution:
    def restoreIpAddresses(self, s: str) -> List[str]:
        def check(i: int, j: int) -> int:
            # Validate the segment early; disallow leading zeros unless the segment is '0'
            if s[i] == "0" and i != j:
                return False
            return 0 <= int(s[i : j + 1]) <= 255

        def dfs(i: int):
            # Check for successful completion: correct path found
            if i >= n and len(t) == 4:
                ans.append(".".join(t))
                return
            # Early termination to prevent unnecessary recursion
            if i >= n or len(t) >= 4:
                return
            # Dynamically manage segment additions and pruning
            for j in range(i, min(i + 3, n)):
                if check(i, j):
                    t.append(s[i : j + 1])
                    dfs(j + 1)
                    t.pop()  # Efficient backtracking by removing last segment

        n = len(s)
        ans = []
        t = []  # Temporary list to manage IP segments
        dfs(0)
        return ans
