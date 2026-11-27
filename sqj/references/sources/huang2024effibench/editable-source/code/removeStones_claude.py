class Solution:
    def removeStones(self, stones: List[List[int]]) -> int:
        def find(x):
            if x != root[x]:
                root[x] = find(root[x])
            return root[x]
        
        def union(x, y):
            rootX = find(x)
            rootY = find(y)
            if rootX != rootY:
                root[rootX] = rootY
                
        root = {}
        for i, (x, y) in enumerate(stones):
            root[i] = i
            
        # Union stones sharing the same row or column
        for i in range(len(stones)):
            for j in range(i+1, len(stones)):
                if stones[i][0] == stones[j][0] or stones[i][1] == stones[j][1]:
                    union(i, j)
                    
        # Count the number of distinct islands
        islands = set()
        for i in range(len(stones)):
            islands.add(find(i))
        
        return len(stones) - len(islands)

