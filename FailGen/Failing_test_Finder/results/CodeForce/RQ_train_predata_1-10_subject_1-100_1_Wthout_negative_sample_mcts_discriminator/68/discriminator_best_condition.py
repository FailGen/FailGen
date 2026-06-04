To solve this problem, we need to determine the maximum possible value of Turing's award, which is the length of the longest increasing subsequence (LIS) of a sequence formed by cells after Alan writes numbers in them. The goal is to compute this LIS length for a given permutation of integers.

### Approach
The key insight is that the LIS of the permutation directly gives us the maximum possible value of Turing's award. This is because the optimal strategy for placing each number in the sequence allows us to build the LIS incrementally.

1. **Compute the LIS**: We use a dynamic programming approach to compute the length of the LIS. This involves maintaining a list where each element represents the smallest possible tail value of all increasing subsequences of a given length.
2. **Check Conditions**: For each test case, we compute the LIS and ensure that the output matches this computed value.

### Solution Code
```python
import bisect

def solve():
    import sys
    input = sys.stdin.read().split()
    ptr = 0
    t = int(input[ptr])
    ptr += 1
    for _ in range(t):
        n = int(input[ptr])
        ptr += 1
        a = list(map(int, input[ptr:ptr + n]))
        ptr += n
        
        tails = []
        for num in a:
            idx = bisect.bisect_left(tails, num)
            if idx == len(tails):
                tails.append(num)
            else:
                tails[idx] = num
        print(len(tails))

solve()
```

### Explanation
1. **Reading Input**: The input is read all at once for efficiency, especially given the constraints.
2. **Processing Each Test Case**: For each test case, we extract the permutation and compute its LIS.
3. **Dynamic Programming for LIS**: We use a list `tails` where each element at index `i` represents the smallest possible tail value of an increasing subsequence of length `i+1`. For each number in the permutation, we find its position in `tails` and update `tails` accordingly.
4. **Output the Result**: The length of `tails` after processing all elements gives the length of the LIS, which is printed as the result.

This approach ensures that we efficiently compute the LIS in O(n log n) time, making it suitable for the given constraints.