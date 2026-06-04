To solve this problem, we need to determine if the first player can force a win in a game where two players alternately reduce the health of a boss, with specific constraints on the moves they can make. The key insight is to use game theory principles, particularly those related to modular arithmetic, to determine the winning and losing positions.

### Approach
The problem can be approached by understanding the game dynamics and applying principles from combinatorial game theory. The main idea is to check if the first player can force the second player into a losing position by making optimal moves. The solution involves the following steps:

1. **Game Analysis**: The game is analyzed to determine the conditions under which the first player can win. The key insight is that if the initial health `n` of the boss is a multiple of `m + 1` (where `m` is the maximum damage a player can deal), the second player can always mirror the first player's moves and win. Otherwise, the first player can force a win.

2. **Modular Arithmetic**: The solution leverages modular arithmetic to determine if the initial health `n` is a multiple of `m + 1`. If `n` is a multiple, the second player can win; otherwise, the first player can win.

3. **Efficient Check**: For each test case, we check if `n` is greater than `m` and if `n` modulo `m + 1` is zero. If both conditions are met, the first player cannot win; otherwise, they can.

### Solution Code
```python
from typing import List, Tuple

def Hyper_Smawk_Bros(test_cases: List[Tuple[int, int]]) -> List[str]:
    results = []
    for n, m in test_cases:
        if n > m and (n % (m + 1)) == 0:
            results.append("NO")
        else:
            results.append("YES")
    return results
```

### Explanation
- **Modular Check**: The solution checks if `n` is a multiple of `m + 1` using the modulo operation. If `n % (m + 1) == 0`, it means `n` is a multiple, and the first player cannot force a win, so we append "NO" to the results.
- **Optimal Play**: If `n` is not a multiple of `m + 1`, the first player can make a move that forces the second player into a losing position, so we append "YES" to the results.
- **Efficiency**: The solution efficiently processes each test case in constant time, making it suitable for large inputs up to the constraint limits.

This approach ensures that we correctly determine the winner for each test case by leveraging game theory principles and modular arithmetic, providing an optimal and efficient solution.