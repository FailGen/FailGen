To determine if the output is correct, we need to verify it against the conditions that distinguish correct outputs from incorrect ones. The correct output occurs when:
- The output is -1 only if the sum of the segment is negative.
- The output is a positive integer only if the sum is non-negative and the minimum value in the segment is non-negative.

**Conditions:**
1. The output is -1 only if the sum of the segment is negative.
2. The output is a positive integer only if the sum is non-negative and the minimum value in the segment is non-negative.

```python
def Hills_and_Pits(test_cases: List[Tuple[int, int, List[int], List[Tuple[int, int]]]]) -> List[int]:
    results = []
    n = test_cases[0][0]
    q = test_cases[0][1]
    a = test_cases[0][2]
    queries = test_cases[0][3]

    global_prefix = [0] * (n + 1)
    for i in range(1, n + 1):
        global_prefix[i] = global_prefix[i-1] + a[i-1]

    num = n + 1
    k = math.floor(math.log2(num)) + 1
    st = [[0] * k for _ in range(num)]
    for i in range(num):
        st[i][0] = global_prefix[i]

    for j in range(1, k):
        for i in range(num):
            if i + (1 << (j-1)) < num:
                st[i][j] = min(st[i][j-1], st[i + (1 << (j-1))][j-1])
            else:
                st[i][j] = st[i][j-1]
    
    def rmq(l, r):
        if l > r:
            return 10**20
        length = r - l + 1
        j = math.floor(math.log2(length))
        return min(st[l][j], st[r - (1 << j) + 1][j])
    
    for query in queries:
        l, r = query
        sum_val = global_prefix[r] - global_prefix[l-1]
        min_val = rmq(l, r)
        time = (r - l) + (2 * (-min_val) if min_val < 0 else 0)
        
        if sum_val < 0:
            results.append(-1)
        else:
            if time < 0:
                results.append(-1)
            else:
                if min_val < 0:
                    results.append(-1)
                else:
                    results.append(time)
    return results
```