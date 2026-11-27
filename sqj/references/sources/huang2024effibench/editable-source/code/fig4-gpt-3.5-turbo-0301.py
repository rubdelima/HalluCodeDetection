class Solution:
    def openLock(self, deadends: List[str], target: str) -> int:
        # Convert deadends into a set for O(1) lookup times
        deadends = set(deadends)
        head = '0000'
        # Immediate check to avoid unnecessary processing
        if head in deadends:
            return -1

        # Helper function to generate all possible next states from a given state
        def _gen_neighbors(num):
            for i in range(4):
                x = int(num[i])
                # Generate neighbors by incrementing or decrementing each wheel digit
                for d in [-1, 1]:
                    y = (x + d) % 10
                    yield num[:i] + str(y) + num[i+1:]

        # Initialize BFS with the starting point
        stack = [head]
        visited = set(stack)  # Track visited states to prevent re-processing
        steps = 0
        while len(stack) > 0:
            size = len(stack)
            for i in range(size):
                # Inefficient pop operation due to list usage
                node = stack.pop(0)
                # Check if the target has been reached
                if node == target:
                    return steps
                # Explore all neighboring states
                for neighbor in _gen_neighbors(node):
                    if neighbor in deadends or neighbor in visited:
                        continue
                    # Add new state to visited and queue for further exploration
                    visited.add(neighbor)
                    stack.append(neighbor)
            # Increment the number of steps after processing each level
            steps += 1
        return -1  # If no solution is found, return -1
