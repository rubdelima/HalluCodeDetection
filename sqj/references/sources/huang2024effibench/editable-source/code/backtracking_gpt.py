class Solution:
    def restoreIpAddresses(self, s: str) -> List[str]:
        result = []
        n = len(s)

        # Generate all possible segment splits through iterative nested loops
        for i in range(1, min(4, n - 2) + 1):
            for j in range(i + 1, min(i + 4, n - 1) + 1):
                for k in range(j + 1, min(j + 4, n) + 1):
                    s1 = s[:i]
                    s2 = s[i:j]
                    s3 = s[j:k]
                    s4 = s[k:]
                    # Delayed validation results in more recursive stack consumption
                    if self.isValid(s1) and self.isValid(s2) and self.isValid(s3) and self.isValid(s4):
                        result.append(s1 + "." + s2 + "." + s3 + "." + s4)
        return result

    def isValid(self, s: str) -> bool:
        # Perform checks after generating all combinations, less efficient in pruning
        if len(s) == 0 or len(s) > 3 or (s[0] == '0' and len(s) > 1) or int(s) > 255:
            return False
        return True
