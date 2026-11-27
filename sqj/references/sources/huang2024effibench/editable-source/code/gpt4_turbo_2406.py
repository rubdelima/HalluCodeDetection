from typing import List

class Solution:
    def minGroups(self, intervals: List[List[int]]) -> int:
        points = []
        for start, end in intervals:
            points.append((start, 1))  # Record as the start of an interval
            points.append((end + 1, -1))  # Record as the end of an interval
        points.sort()
        
        # Sweep line algorithm to find the maximum number of overlapping intervals
        max_overlap = 0
        current_overlap = 0
        for _, diff in points:
            current_overlap += diff
            max_overlap = max(max_overlap, current_overlap)
        
        return max_overlap