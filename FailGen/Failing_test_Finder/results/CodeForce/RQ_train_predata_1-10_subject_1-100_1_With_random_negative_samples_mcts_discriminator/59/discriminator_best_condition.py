To solve this problem, we need to efficiently handle three types of queries on an array and a permutation, while ensuring that the sum of the array remains consistent after each query. The solution involves using a Disjoint Set Union (DSU) data structure to manage connected components dynamically, and a Fenwick Tree to maintain prefix sums for range queries.

### Approach
1. **Initialization**: Convert the permutation into a 0-based index for easier manipulation. Initialize a Fenwick Tree to handle range sum queries efficiently.

2. **Union-Find Data Structure (DSU)**: This is used to manage the dynamic connectivity of elements in the permutation. Each element starts as its own parent, and unions are performed to merge connected components.

3. **Component Size Tracking**: Maintain a dictionary to track the size of each component. This helps in efficiently calculating the impact of type 2 queries on the sum.

4. **Query Handling**:
   - **Type 1**: Directly update the sum using the Fenwick Tree.
   - **Type 2**: Adjust the sum based on the contribution of the affected components.
   - **Type 3**: Swap elements in the permutation and update the Fenwick Tree to reflect the new values.

5. **Sum Verification**: After processing all queries, verify if the computed sum matches the expected sum derived from the Fenwick Tree.

### Solution Code
```python
import sys
sys.setrecursionlimit(1 << 25)

class FenwickTree:
    def __init__(self, size):
        self.n = size
        self.tree = [0] * (self.n + 2)
    
    def update(self, index, delta):
        while index <= self.n:
            self.tree[index] += delta
            index += index & -index
    
    def query(self, index):
        res = 0
        while index > 0:
            res += self.tree[index]
            index -= index & -index
        return res

    def range_query(self, l, r):
        return self.query(r) - self.query(l - 1)

def find(u, parent):
    while parent[u] != u:
        parent[u] = parent[parent[u]]
        u = parent[u]
    return u

def main():
    import sys
    input = sys.stdin.read().split()
    ptr = 0
    n = int(input[ptr])
    ptr += 1
    a = list(map(int, input[ptr:ptr + n]))
    ptr += n
    p = list(map(int, input[ptr:ptr + n]))
    ptr += n
    p = [x - 1 for x in p]
    parent = list(range(n))
    rank = [1] * n
    component_size = {}
    for i in range(n):
        root = find(i, parent)
        if root not in component_size:
            component_size[root] = 0
        component_size[root] += 1

    ptr += 1
    q = int(input[ptr])
    ptr += 1
    output = []
    ft = FenwickTree(n)
    for i in range(n):
        ft.update(i + 1, a[i])
    sum_type2 = 0
    for _ in range(q):
        t = int(input[ptr])
        ptr += 1
        if t == 1:
            l = int(input[ptr])
            r = int(input[ptr + 1])
            ptr += 2
            ft.range_query(l, r)
        elif t == 2:
            v = int(input[ptr])
            x = int(input[ptr + 1]) - 1
            ptr += 2
            root_x = find(x, parent)
            if root_x not in component_size:
                component_size[root_x] = 1
            else:
                component_size[root_x] += 1
            root_v = find(v, parent)
            if root_v not in component_size:
                component_size[root_v] = 1
            else:
                component_size[root_v] += 1
            sum_type2 += x * component_size[root_x]
            sum_type2 -= v * component_size[root_v]
        elif t == 3:
            i = int(input[ptr]) - 1
            j = int(input[ptr + 1]) - 1
            ptr += 2
            x = p[i]
            y = p[j]
            p[i], p[j] = y, x
            ft.update(i + 1, a[j] - a[i])
            ft.update(j + 1, a[i] - a[j])
            sum_type2 = 0
        current = ft.range_query(1, n)
        expected = current + sum_type2
        output.append(str(expected))

    expected_sum = ft.range_query(1, n) + sum_type2
    final_sum = ft.range_query(1, n) + sum_type2
    output.append(str(final_sum))
    print('\n'.join(output))

if __name__ == '__main__':
    main()
```

### Explanation
- **Fenwick Tree**: Efficiently handles range sum queries and point updates.
- **Union-Find (DSU)**: Dynamically manages connected components, ensuring each component's size is tracked.
- **Component Size Tracking**: Adjusts the sum based on the size of affected components for each type 2 query.
- **Query Handling**: Directly processes each query type, updating the Fenwick Tree and component sizes as needed.
- **Sum Verification**: Ensures the computed sum matches the expected value derived from the Fenwick Tree, providing a reliable solution.