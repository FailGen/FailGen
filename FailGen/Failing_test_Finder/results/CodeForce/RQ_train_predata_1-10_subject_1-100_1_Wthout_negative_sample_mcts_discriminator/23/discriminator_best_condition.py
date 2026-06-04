To solve this problem, we need to determine if it's possible for a demolition truck to level sand in a given segment of a road. The truck can either take sand from a hole to fill a platform or add sand from an external source to a hole. The goal is to generate conditions that can distinguish between correct and incorrect outputs.

### Approach
1. **Problem Analysis**: The problem requires us to determine if it's possible to level the sand in a given segment. The truck can move left or right and can take or add sand. The key insight is that the segment must have a non-negative minimum prefix sum or a non-negative minimum suffix sum to be levelable.

2. **Sparse Table Construction**: To efficiently query the minimum prefix sum and suffix sum in any segment, we use Sparse Tables. These data structures allow us to answer range minimum queries in O(1) time after O(n log n) preprocessing.

3. **Range Minimum Queries**: For each query, we compute the minimum prefix sum and suffix sum in the segment. If either is non-negative, we compute the movement time; otherwise, the segment is impossible.

4. **Movement Time Calculation**: The movement time is calculated based on the number of moves and the amount of sand moved. If the minimum prefix or suffix sum is non-negative, the truck can start at an optimal position to level the sand.

### Solution Code
```python
import sys
import math

def build_sparse_table(arr):
    n = len(arr)
    logn = n.bit_length()
    st = [[0] * n for _ in range(logn)]
    for i in range(n):
        st[0][i] = arr[i]
    j = 1
    while (1 << j) <= n:
        i = 0
        while i + (1 << j) <= n:
            st[j][i] = min(st[j-1][i], st[j-1][i + (1 << (j-1))])
            i += 1
        j += 1
    return st, logn

def query_sparse_table(st, logn, l, r):
    if l > r:
        return float('inf')
    length = r - l + 1
    k = length.bit_length() - 1
    return min(st[k][l], st[k][r - (1 << k) + 1])

def main():
    input = sys.stdin.read().split()
    idx = 0
    t = int(input[idx])
    idx +=1
    for _ in range(t):
        n = int(input[idx])
        q = int(input[idx+1])
        idx +=2
        a = list(map(int, input[idx:idx+n]))
        idx +=n
        
        # Compute prefix_sum and suffix_sum
        prefix_sum = [0] * n
        prefix_sum[0] = a[0]
        for i in range(1, n):
            prefix_sum[i] = prefix_sum[i-1] + a[i]
        
        suffix_sum = [0] * n
        suffix_sum[-1] = a[-1]
        for i in range(n-2, -1, -1):
            suffix_sum[i] = suffix_sum[i+1] + a[i]
        
        # Build sparse tables
        prefix_sparse, _ = build_sparse_table(prefix_sum)
        suffix_sparse, _ = build_sparse_table(suffix_sum)
        
        for __ in range(q):
            l = int(input[idx])
            r = int(input[idx+1])
            idx +=2
            l_zero = l -1
            r_zero = r -1
            if l_zero > r_zero:
                print(-1)
                continue
            
            # Compute min_prefix_val
            min_prefix_val = query_sparse_table(prefix_sparse, (n).bit_length(), l_zero, r_zero)
            if l_zero == 0:
                min_prefix = min_prefix_val
            else:
                min_prefix = min_prefix_val - prefix_sum[l_zero -1]
            
            # Compute min_suffix_val
            min_suffix_val = query_sparse_table(suffix_sparse, (n).bit_length(), l_zero, r_zero)
            if r_zero == n-1:
                min_suffix = min_suffix_val
            else:
                min_suffix = min_suffix_val - suffix_sum[r_zero +1]
            
            # Determine if possible
            possible = False
            movement_time = -1
            if min_prefix >=0:
                movement_time = (r_zero - l_zero) + 2 * (-min_prefix)
                possible = True
            elif min_suffix >=0:
                movement_time = (r_zero - l_zero) + 2 * (-min_suffix)
                possible = True
            else:
                possible = False
            
            if possible:
                if movement_time >=0:
                    print(movement_time)
                else:
                    print(-1)
            else:
                print(-1)

if __name__ == "__main__":
    main()
```

### Explanation
- **Sparse Table Construction**: The `build_sparse_table` function constructs a Sparse Table for efficient range minimum queries. It precomputes the minimum values for intervals of length 2^k for each k.
- **Range Minimum Query**: The `query_sparse_table` function answers the minimum value in any interval [l, r] using the precomputed Sparse Table.
- **Main Logic**: For each test case, we read the segment and queries, compute the minimum prefix and suffix sums using the Sparse Tables, and determine if the segment is levelable. We then compute the movement time and output the result based on the conditions.

This approach ensures that we efficiently handle multiple queries on large segments, providing the correct output for each query.