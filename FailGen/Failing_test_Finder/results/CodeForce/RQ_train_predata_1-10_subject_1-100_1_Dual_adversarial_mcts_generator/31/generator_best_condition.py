To solve this problem, we need to determine if a peach tree remains healthy after performing a series of operations. Each operation can either increase the number of peaches on a subtree or decrease them. The tree is considered healthy if every node has at least as many peaches as it requires.

### Approach
1. **Tree Representation**: Represent the tree using an adjacency list and compute the parent-child relationships using a BFS traversal.
2. **Subtree Sizes and Ranges**: Compute the in-time and out-time for each node to determine the range of nodes in each subtree. This helps in efficiently applying range updates and queries.
3. **Segment Tree**: Use a segment tree to maintain and query the maximum value of `a_i - b_i` for each node. This helps in quickly determining if the tree remains healthy after each operation.
4. **Operations Handling**: For each operation, update the segment tree to reflect the changes in the number of peaches. After each operation, check if the maximum value in the segment tree is non-negative, indicating the tree is healthy.

### Solution Code
```python
import sys
from collections import deque

def main():
    input = sys.stdin.read
    data = input().split()
    ptr = 0
    t = int(data[ptr])
    ptr += 1
    for _ in range(t):
        n = int(data[ptr])
        q = int(data[ptr+1])
        ptr += 2
        p = list(map(int, data[ptr:ptr+n-1]))
        ptr += n-1
        b = list(map(int, data[ptr:ptr+n]))
        ptr += n
        
        # Build the tree
        children = [[] for _ in range(n+1)]
        parent = [0]*(n+1)
        for i in range(2, n+1):
            p_i = p[i-2]
            children[p_i].append(i)
            parent[i] = p_i
        
        # Compute in_time, out_time, sum_b
        in_time = [0] * (n+1)
        out_time = [0] * (n+1)
        stack = [(1, False)]
        time = 0
        while stack:
            node, visited = stack.pop()
            if visited:
                out_time[node] = time
                time += 1
            else:
                time += 1
                in_time[node] = time
                stack.append((node, True))
                for child in reversed(children[node]):
                    stack.append((child, False))
        
        # Initialize sum_b
        sum_b = b.copy()
        size = 1
        while size < n:
            size <<= 1
        data_st = [-float('inf')] * (2 * size)
        for i in range(n):
            data_st[size + i] = sum_b[i]
        for i in range(size - 1, 0, -1):
            data_st[i] = max(data_st[i << 1], data_st[i << 1 | 1])
        
        # Process operations
        a = [0] * (n + 1)
        q_list = []
        for __ in range(q):
            t_op = int(data[ptr])
            x = int(data[ptr+1])
            v = int(data[ptr+2])
            ptr += 3
            q_list.append((t_op, x, v))
        
        # Function to push down the lazy value
        def push_down(node, l, r):
            if lazy[node] != -float('inf'):
                mid = (l + r) // 2
                left = 2 * node
                right_node = 2 * node + 1
                data_st[left] = max(data_st[left], lazy[node] + sum_b[l])
                data_st[right_node] = max(data_st[right_node], lazy[node] + sum_b[mid+1])
                lazy[left] = max(lazy[left], lazy[node])
                lazy[right_node] = max(lazy[right_node], lazy[node])
                lazy[node] = -float('inf')
        
        # Segment tree query
        def range_max(a, b, node, l, r):
            if b < l or r < a:
                return -float('inf')
            if a <= l and r <= b:
                return data_st[node]
            push_down(node, l, r)
            mid = (l + r) // 2
            left_val = range_max(a, b, 2*node, l, mid)
            right_val = range_max(a, b, 2*node+1, mid+1, r)
            return max(left_val, right_val)
        
        # Segment tree range update
        def range_add(a, b, val, node, l, r):
            if b < l or r < a:
                return
            if a <= l and r <= b:
                data_st[node] += val
                lazy[node] = max(lazy[node], data_st[node])
                return
            push_down(node, l, r)
            mid = (l + r) // 2
            range_add(a, b, val, 2*node, l, mid)
            range_add(a, b, val, 2*node+1, mid+1, r)
            data_st[node] = max(data_st[2*node], data_st[2*node+1])
        
        # Compute in_time and out_time for each node
        in_list = in_time[1:n+1]
        out_list = out_time[1:n+1]
        
        results = []
        for op in q_list:
            t_op, x, v = op
            a_in = in_time[x]
            a_out = out_time[x]
            
            if t_op == 1:
                # Growth operation
                a[a_in:a_out+1] = [a[i] + v for i in range(a_in-1, a_out)]
                # Update segment tree
                range_add(a_in, a_out, v, 1, 1, size)
            else:
                # Harvest operation
                a[a_in:a_out+1] = [a[i] - v for i in range(a_in-1, a_out)]
                # Update segment tree
                range_add(a_in, a_out, -v, 1, 1, size)
            
            max_val = range_max(1, n, 1, 0, size-1)
            if max_val >= 0:
                results.append("YES")
            else:
                results.append("NO")
        print('\n'.join(results))

if __name__ == "__main__":
    main()
```

### Explanation
1. **Tree Construction**: The tree is built using an adjacency list where each node's parent is determined using BFS.
2. **In-Time and Out-Time Calculation**: Using a DFS traversal, we compute the in-time and out-time for each node to determine the range of nodes in each subtree.
3. **Segment Tree Initialization**: The segment tree is initialized with values representing the required number of peaches for each node.
4. **Handling Operations**: For each operation, we update the segment tree to reflect the changes in the number of peaches. We then check if the tree remains healthy by querying the maximum value in the segment tree.
5. **Output**: After each operation, we output whether the tree is healthy based on the segment tree's maximum value.

This approach efficiently handles the range updates and queries required for each operation, ensuring that we can determine the health of the tree after each operation.