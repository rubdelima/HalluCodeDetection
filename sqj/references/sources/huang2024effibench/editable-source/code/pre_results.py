Total time: 23.5891 s
File: 752_tmp.py
Function: openLock at line 24

Line #      Hits         Time  Per Hit   % Time  Line Contents
==============================================================
    24                                               @profile
    25                                               def openLock(self, deadends: List[str], target: str) -> int:
    26       200      14151.9     70.8      0.1          @profile
    27       200        107.6      0.5      0.0          def neighbors(node):
    28                                                       for i in range(4):
    29                                                           x = int(node[i])
    30                                                           for d in (-1, 1):
    31                                                               y = (x + d) % 10
    32                                                               yield node[:i] + str(y) + node[i+1:]
    33                                                   
    34       100        189.1      1.9      0.0          dead = set(deadends)
    35       100        125.8      1.3      0.0          queue = deque([('0000', 0)])
    36       100         58.8      0.6      0.0          seen = {'0000'}
    37                                                   
    38    478172     109953.5      0.2      0.5          while queue:
    39    478172     183034.8      0.4      0.8              node, depth = queue.popleft()
    40    478172     113871.5      0.2      0.5              if node == target: 
    41       100         18.8      0.2      0.0                  return depth
    42    478072     105351.0      0.2      0.4              if node in dead: 
    43       253         44.3      0.2      0.0                  continue
    44   4300371   21651001.1      5.0     91.8              for nei in neighbors(node):
    45   3822552     969789.3      0.3      4.1                  if nei not in seen:
    46    576544     200262.9      0.3      0.8                      seen.add(nei)
    47    576544     241153.3      0.4      1.0                      queue.append((nei, depth + 1))
    48                                                   
    49                                                   return -1

Total time: 0.0129757 s
File: 752_tmp.py
Function: neighbors at line 26

Line #      Hits         Time  Per Hit   % Time  Line Contents
==============================================================
    26                                                   @profile
    27                                                   def neighbors(node):
    28      5345       1206.2      0.2      9.3              for i in range(4):
    29      4276       1595.9      0.4     12.3                  x = int(node[i])
    30     12828       2305.9      0.2     17.8                  for d in (-1, 1):
    31      8552       2248.4      0.3     17.3                      y = (x + d) % 10
    32      8552       5619.3      0.7     43.3                      yield node[:i] + str(y) + node[i+1:]