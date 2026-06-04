To solve this problem, we need to determine the minimum number of coins required to sort a binary string in increasing order. The operation allowed is to choose any substring and sort it, with the cost being based on the difference between the counts of '0's and '1's in the substring.

### Approach
The key insight is to recognize that the minimum number of coins required is directly related to the number of transitions from '1' to '0' in the string. Each transition from '1' to '0' represents a necessary operation to sort the string. Therefore, the solution involves counting these transitions.

### Solution Code
```python
t = int(input())
for _ in range(t):
    n = int(input())
    s = input().strip()
    res = 0
    for i in range(n-1):
        if s[i] == '1' and s[i+1] == '0':
            res += 1
    print(res)
```

### Explanation
1. **Input Reading**: Read the number of test cases.
2. **Processing Each Test Case**: For each test case, read the binary string and count the number of transitions from '1' to '0'.
3. **Counting Transitions**: For each position in the string, check if the current character is '1' and the next character is '0'. If so, increment the result counter.
4. **Output the Result**: Print the result for each test case, which is the count of '10' transitions.

This approach efficiently determines the minimum number of operations (and thus coins) required by focusing on the necessary transitions, ensuring optimal performance even for large input sizes.