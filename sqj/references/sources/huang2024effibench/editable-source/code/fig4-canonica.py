class Solution:
    def openLock(self, deadends: List[str], target: str) -> int:
        # Function to generate all possible next states for a given state
        def next(s):
            res = []
            s = list(s)
            for i in range(4):
                c = s[i]
                # Decrement the wheel value
                s[i] = '9' if c == '0' else str(int(c) - 1)
                res.append(''.join(s))
                # Increment the wheel value
                s[i] = '0' if c == '9' else str(int(c) + 1)
                res.append(''.join(s))
                # Restore original wheel value
                s[i] = c
            return res

        # Function to expand the search frontier in one direction
        def extend(m1, m2, q):
            for _ in range(len(q)):
                p = q.popleft()  # Efficient pop from deque
                step = m1[p]
                for t in next(p):
                    if t in s or t in m1:
                        continue
                    # Check if paths meet; if so, return the combined steps
                    if t in m2:
                        return step + 1 + m2[t]  # Early termination when paths intersect
                    # Record steps to reach new state and add to the queue
                    m1[t] = step + 1
                    q.append(t)
            return -1

        # Main function to perform bidirectional BFS
        def bfs():
            # Initial setups for BFS: maps and queues for both directions
            m1, m2 = {"0000": 0}, {target: 0}
            q1, q2 = deque(['0000']), deque([target])
            while q1 and q2:
                # Alternate between expanding the front from start and target
                t = extend(m1, m2, q1) if len(q1) <= len(q2) else extend(m2, m1, q2)
                if t != -1:
                    return t  # Return the total steps if a meeting point is found
            return -1

        if target == '0000':
            return 0
        s = set(deadends)
        if '0000' in s:
            return -1
        return bfs()  # Start the bidirectional BFS process
