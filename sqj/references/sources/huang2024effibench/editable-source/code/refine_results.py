Total time: 0.528774 s
File: 752_tmp.py
Function: openLock at line 24

Line #      Hits         Time  Per Hit   % Time  Line Contents
==============================================================
    24                                               @profile
    25                                               def openLock(self, deadends: List[str], target: str) -> int:
    26         6        258.5     43.1      0.0          @profile
    27         6          2.2      0.4      0.0          def neighbors(node):
    28                                                       for i in range(4):
    29                                                           x = int(node[i])
    30                                                           for d in (-1, 1):
    31                                                               y = (x + d) % 10
    32                                                               yield node[:i] + str(y) + node[i+1:]
    33                                                   
    34         3          3.5      1.2      0.0          dead = set(deadends)
    35         3          4.0      1.3      0.0          queue = deque([('0000', 0)])
    36         3          1.6      0.5      0.0          seen = {'0000'}
    37                                                   
    38     10877       2325.3      0.2      0.4          while queue:
    39     10876       3994.1      0.4      0.8              node, depth = queue.popleft()
    40     10876       2390.6      0.2      0.5              if node == target: 
    41         2          0.4      0.2      0.0                  return depth
    42     10874       2310.2      0.2      0.4              if node in dead: 
    43        12          2.1      0.2      0.0                  continue
    44     97758     486431.9      5.0     92.0              for nei in neighbors(node):
    45     86896      21701.2      0.2      4.1                  if nei not in seen:
    46     11602       4038.1      0.3      0.8                      seen.add(nei)
    47     11602       5310.8      0.5      1.0                      queue.append((nei, depth + 1))
    48                                                   
    49         1          0.2      0.2      0.0          return -1

Total time: 0.12644 s
File: 752_tmp.py
Function: neighbors at line 26

Line #      Hits         Time  Per Hit   % Time  Line Contents
==============================================================
    26                                                   @profile
    27                                                   def neighbors(node):
    28     49955      12646.4      0.3     10.0              for i in range(4):
    29     39964      15163.9      0.4     12.0                  x = int(node[i])
    30    119892      24664.6      0.2     19.5                  for d in (-1, 1):
    31     79928      20119.9      0.3     15.9                      y = (x + d) % 10
    32     79928      53844.7      0.7     42.6                      yield node[:i] + str(y) + node[i+1:]