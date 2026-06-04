To solve this problem, we need to determine the minimum number of coins required to sort a binary string in increasing order. The allowed operation is to select a substring, sort it, and pay a cost based on the number of 0s and 1s in the substring.

### Approach
1. **Identify Transitions**: A transition is defined as a point where a '1' is immediately followed by a '0' in the string. This is crucial because each transition indicates a point where the string is not in sorted order.
2. **Count '101' Patterns**: A '101' pattern is identified when a '1' is followed by a '0' and then another '1'. This pattern indicates a local peak that can be efficiently handled with a single operation.
3. **Calculate Cost**: The minimum number of coins is derived by counting the number of transitions and adjusting for any '101' patterns. Each '101' pattern reduces the number of required operations because a single operation can cover two transitions efficiently.

### Solution Code
```python
t = int(input())
for _ in range(t):
    n = int(input())
    s = input().strip()
    transitions = 0
    count_101 = 0
    for i in range(len(s)-1):
        if s[i] == '1' and s[i+1] == '0':
            transitions += 1
    for i in range(len(s)-2):
        if s[i] == '1' and s[i+1] == '0' and s[i+2] == '1':
            count_101 += 1
    cost = max(0, transitions - count_101)
    print(cost)
```

### Explanation
- **Transitions**: Each transition from '1' to '0' indicates a point where the string is out of order. Counting these transitions helps us understand how many points need correction.
- **'101' Patterns**: These patterns indicate that two transitions can be handled with a single efficient operation, reducing the total number of operations needed.
- **Cost Calculation**: The cost is calculated by subtracting the number of '101' patterns from the number of transitions. This gives the minimum number of operations needed to sort the string.

This approach ensures that we efficiently count the necessary operations and adjust for any patterns that can be handled with fewer operations, thus minimizing the total cost.