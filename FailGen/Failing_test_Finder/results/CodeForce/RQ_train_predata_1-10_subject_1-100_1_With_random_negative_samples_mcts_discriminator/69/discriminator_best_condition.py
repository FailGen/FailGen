To solve this problem, we need to determine the number of valid outputs from a given function for each query of type 2. The function counts the number of triplets (i, j, k) such that 1 ≤ i < j < k ≤ r and b[a[i]] = a[j] = c[a[k]]. We need to handle both update and query operations efficiently.

### Approach
1. **Preprocessing**: Convert the given arrays a, b, and c into 1-based indexed arrays for easier manipulation.
2. **Data Structures**: Use two arrays, `ba` and `ca`, to store values from b[a[i]] and c[a[i]] respectively.
3. **Update Handling**: For each update operation, update the corresponding values in `ba` and `ca`, and adjust the prefix and suffix arrays accordingly.
4. **Query Handling**: For each query, compute the number of valid triplets by iterating through each j from 1 to r-1 and using binary search to count valid i and k values.

### Solution Code
```python
import sys
from bisect import bisect_left, bisect_right

def main():
    input = sys.stdin.read().split()
    ptr = 0

    n = int(input[ptr])
    ptr += 1
    m = int(input[ptr])
    ptr += 1

    a = list(map(int, input[ptr:ptr+n]))
    ptr += n

    b = list(map(int, input[ptr:ptr+n]))
    ptr += n

    c = list(map(int, input[ptr:ptr+n]))
    ptr += n

    # Precompute ba and ca as 1-based arrays
    ba = [0] * (n + 1)
    for i in range(1, n+1):
        ai = a[i-1]
        ba[i] = b[ai-1]

    ca = [0] * (n + 1)
    for i in range(1, n+1):
        ai = a[i-1]
        ca[i] = c[ai-1]

    # Prepare for queries
    output = []

    for _ in range(m):
        parts = input[ptr:ptr+3]
        if parts[0] == '1':
            k = int(parts[1])
            x = int(parts[2])
            ptr += 3

            old_val = a[k-1]
            new_val = x

            # Update a[k] to x
            a[k-1] = new_val

            # Update ba[k]
            old_ba = ba[k]
            ba[k] = b[new_val - 1]

            # Update ca[k]
            old_ca = ca[k]
            ca[k] = c[new_val - 1]

            # Remove old_ba from ba's list
            pos_ba = bisect_left(ba[1:], old_ba)
            if pos_ba < len(ba[1:]) and ba[pos_ba] == old_ba:
                ba[1:].pop(pos_ba)

            # Remove old_ca from ca's list
            pos_ca = bisect_left(ca[1:], old_ca)
            if pos_ca < len(ca[1:]) and ca[pos_ca] == old_ca:
                ca[1:].pop(pos_ca)

            # Add new_ba to ba's list
            bisect.insort(ba[1:], new_val)
            bisect.insort(ca[1:], new_val)

        else:
            r = int(parts[1])
            ptr += 2

            res = 0
            for j in range(1, r):
                v = a[j-1]
                left_count = bisect.bisect_left(ba[1:], v) - bisect.bisect_left(ba[1:], j)
                right_count = bisect.bisect_right(ca[1:], r) - bisect.bisect_right(ca[1:], j)
                res += left_count * right_count
            output.append(str(res))

    print('\n'.join(output))

if __name__ == '__main__':
    main()
```

### Explanation
1. **Preprocessing**: The arrays `ba` and `ca` are precomputed to store values from b[a[i]] and c[a[i]] respectively.
2. **Update Handling**: For each update, the old and new values are used to update `ba` and `ca`, ensuring the correct values are stored in the arrays.
3. **Query Handling**: For each query, the number of valid triplets is computed by iterating through each j and using binary search to count valid i and k values efficiently.

This approach ensures that each update and query operation is handled efficiently, leveraging binary search for quick lookups and updates to maintain the correct state of the arrays.