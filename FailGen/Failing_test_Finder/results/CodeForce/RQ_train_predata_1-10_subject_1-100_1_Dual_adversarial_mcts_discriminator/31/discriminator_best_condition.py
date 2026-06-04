To solve this problem, we need to determine if the peach tree can be healthy after performing a series of operations. Each operation can either increase the growth of a specific node or decrease the harvest of a specific node. The tree is considered healthy if every node has at least the required number of peaches.

### Approach
1. **Tree Representation**: Represent the tree using an adjacency list where each node points to its children.
2. **DFS Traversal**: Perform a Depth-First Search (DFS) to compute the in-time, out-time, and the sum of required peaches for each subtree.
3. **Segment Tree**: Use a segment tree to efficiently manage range updates and range maximum queries. This helps in tracking the number of growth operations affecting each subtree and checking if the conditions for health are met after each operation.

### Solution Code
```python
import sys
sys.setrecursionlimit(1 << 25)

def compute_in_out_b(in_, out_, sum_b, b, root, children):
    in_time = 0
    stack = [(root, False)]
    while stack:
        node, visited = stack.pop()
        if visited:
            sum_b[node] = b[node-1]
            for child in children[node]:
                sum_b[node] += sum_b[child]
        else:
            in_time += 1
            in_[node] = in_time
            stack.append((node, True))
            for child in reversed(children[node]):
                stack.append((child, False))
    out_time = [0] * (n + 1)
    stack = [(root, False)]
    while stack:
        node, visited = stack.pop()
        if visited:
            out_time[node] = in_time
        else:
            stack.append((node, True))
            for child in children[node]:
                stack.append((child, False))
    return in_time, in_, out_time

def main():
    import sys
    input = sys.stdin.read
    data = input().split()
    idx = 0
    t = int(data[idx])
    idx += 1
    for _ in range(t):
        n = int(data[idx])
        q = int(data[idx+1])
        idx +=2
        p = list(map(int, data[idx:idx+n-1]))
        idx +=n-1
        b = list(map(int, data[idx:idx+n]))
        idx +=n
        # Build children list
        children = [[] for _ in range(n+1)]
        for i in range(2, n+1):
            parent = p[i-2]
            children[parent].append(i)
        # Initialize in, out, sum_b
        in_ = [0]*(n+1)
        out_time = [0]*(n+1)
        sum_b = [0]*(n+1)
        in_time, in_array, out_array = compute_in_out_b(in_, out_time, sum_b, b, 1, children)
        # Initialize segment tree
        data_st = sum_b[1:n+1]
        class SegmentTree:
            def __init__(self, data):
                self.n = len(data)
                self.size = 1
                while self.size < self.n:
                    self.size <<=1
                self.min_val = -float('inf')
                self.tree = [self.min_val] * (2 * self.size)
                self.lazy = [0] * (2 * self.size)
                for i in range(self.n):
                    self.tree[self.size + i] = data[i]
                for i in range(self.size -1, 0, -1):
                    self.tree[i] = max(self.tree[2*i], self.tree[2*i+1])
            def push(self, node, l, r):
                if self.lazy[node] != 0:
                    mid = (l + r) // 2
                    left_node = 2 * node
                    right_node = 2 * node +1
                    self.tree[left_node] += self.lazy[node]
                    self.tree[right_node] += self.lazy[node]
                    self.lazy[left_node] += self.lazy[node]
                    self.lazy[right_node] += self.lazy[node]
                    self.lazy[node] = 0
            def range_add(self, a, b, val, node=1, l=0, r=None):
                if r is None:
                    r = self.size -1
                self.push(node, l, r)
                if a > r or b < l:
                    return
                if a <= l and r <= b:
                    self.lazy[node] += val
                    self.push(node, l, r)
                    return
                mid = (l + r) //2
                self.range_add(a, b, val, 2*node, l, mid)
                self.range_add(a, b, val, 2*node+1, mid+1, r)
                self.tree[node] = max(self.tree[2*node], self.tree[2*node+1])
            def range_max_query(self, a=0, b=None, node=1, l=0, r=None):
                if r is None:
                    r = self.size -1
                if b is None:
                    b = self.size -1
                self.push(node, l, r)
                if a > r or b < l:
                    return -float('inf')
                if a <= l and r <= b:
                    return self.tree[node]
                mid = (l + r) //2
                left_val = self.range_max_query(a, b, 2*node, l, mid)
                right_val = self.range_max_query(a, b, 2*node+1, mid+1, r)
                return max(left_val, right_val)
        st = SegmentTree(data_st)
        for __ in range(q):
            t_op = int(data[idx])
            x = int(data[idx+1])
            v = int(data[idx+2])
            idx +=3
            a = in_[x] -1
            b = out_time[x] -1
            if t_op ==1:
                st.range_add(a, b, 1)
            else:
                st.range_add(a, b, -1)
            max_val = st.range_max_query()
            if max_val >=0:
                print("YES")
            else:
                print("NO")

if __name__ == "__main__":
    main()
```

### Explanation
1. **Tree Representation**: The tree is built using an adjacency list where each node points to its children.
2. **DFS Traversal**: This step computes the in-time, out-time, and the sum of required peaches for each subtree. This helps in efficiently updating the segment tree.
3. **Segment Tree**: This data structure is used to manage range updates and range maximum queries. Each operation updates the segment tree to reflect the number of growth or harvest operations affecting each node's subtree and checks if the health condition is met.

This approach ensures that each operation is handled efficiently, allowing us to determine the health of the tree after each operation in logarithmic time.