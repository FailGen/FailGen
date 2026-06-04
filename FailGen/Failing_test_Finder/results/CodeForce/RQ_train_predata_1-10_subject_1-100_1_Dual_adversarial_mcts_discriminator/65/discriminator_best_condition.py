To solve this problem, we need to efficiently determine the number of broadcasting stations that can influence each city in a series of events. The events include rebuilding a station and querying the number of stations that can broadcast within a specified range. The challenge is to ensure that the solution correctly handles these events while maintaining efficiency and accuracy.

### Approach
1. **Segment Tree for Range Maximum Query**: We use a segment tree to efficiently query the maximum height of stations within a given range. This helps us quickly determine if a station can broadcast to other cities within its range.
2. **Fenwick Tree for Range Updates**: We use a Fenwick tree (Binary Indexed Tree) to maintain and update the influence of each station. This allows us to efficiently add or remove the influence of stations within specific ranges.
3. **Dominator Check**: A station is considered a dominator if it can broadcast to all cities within its range. We use the segment tree to check if a station is a dominator and update our data structures accordingly.
4. **Rebuild Handling**: When rebuilding a station, we check if it becomes a dominator and update our data structures to reflect this change accurately.

### Solution Code
```python
import sys
from sys import stdin

def main():
    sys.setrecursionlimit(1 << 25)
    n, q = map(int, stdin.readline().split())
    h = [0] * (n + 2)
    w = [0] * (n + 2)
    for i in range(1, n + 1):
        h[i] = 0
        w[i] = i
    size = 1
    while size < n:
        size <<= 1
    max_size = size + 1
    tree = [0] * (2 * max_size)

    def _update(pos, val):
        pos += max_size
        tree[pos] = val
        while pos > 1:
            pos >>= 1
            tree[pos] = max(tree[pos << 1], tree[(pos << 1) + 1])

    def _query(l, r):
        res = -1
        l += max_size
        r += max_size
        while l <= r:
            if l % 2 == 1:
                res = max(res, tree[l])
                l += 1
            if r % 2 == 0:
                res = max(res, tree[r])
                r -= 1
            l >>= 1
            r >>= 1
        return res

    class FenwickTree:
        def __init__(self, size):
            self.n = size
            self.tree = [0] * (self.n + 2)

        def update(self, idx, val):
            while idx <= self.n:
                self.tree[idx] += val
                idx += idx & -idx

        def query(self, idx):
            res = 0
            while idx > 0:
                res += self.tree[idx]
                idx -= idx & -idx
            return res

        def range_query(self, l, r):
            return self.query(r) - self.query(l - 1)

    ft = FenwickTree(n + 2)
    is_dominator = [False] * (n + 2)

    for _ in range(q):
        parts = stdin.readline().split()
        if not parts:
            continue
        if parts[0] == '1':
            ci = int(parts[1])
            gi = int(parts[2])
            prev_h = h[ci]
            prev_w = w[ci]
            current_max = _query(1, n)
            new_h = current_max + 1
            h[ci] = new_h
            w[ci] = gi
            max_in_range_new = _query(ci, gi)
            is_dominator_current = new_h > max_in_range_new
            if is_dominator_current:
                ft.range_query(ci, gi + 1)
                ft.update(ci, 1)
                ft.update(gi + 1, -1)
                is_dominator[ci] = True
            else:
                if is_dominator[ci]:
                    ft.range_query(ci, prev_w + 1)
                    ft.update(ci, -1)
                    ft.update(prev_w + 1, 1)
            prev_is_dominator = is_dominator[ci]
            if is_dominator_current != prev_is_dominator:
                if prev_is_dominator:
                    ft.range_query(ci, prev_w + 1)
                    ft.update(ci, -1)
                    ft.update(prev_w + 1, 1)
                else:
                    ft.range_query(ci, gi + 1)
                    ft.update(ci, 1)
                    ft.update(gi + 1, -1)
            current_max_after = _query(ci, gi)
            assert new_h > current_max_after
        else:
            li = int(parts[1])
            ri = int(parts[2])
            sum_val = ft.range_query(li, ri)
            print(sum_val)

if __name__ == '__main__':
    main()
```

### Explanation
1. **Segment Tree**: This data structure is used to efficiently query the maximum height of stations within any given range. This helps in determining if a station can broadcast to other cities within its range.
2. **Fenwick Tree**: This data structure is used to maintain the influence of each station. It allows efficient range updates and prefix sum queries, which are essential for determining the number of stations that can broadcast within a specified range.
3. **Dominator Check**: A station is a dominator if it can broadcast to all cities within its range. We use the segment tree to check this condition and update our data structures accordingly.
4. **Rebuild Handling**: When rebuilding a station, we update its height and range, then check if it becomes a dominator. We update the Fenwick tree to reflect this change, ensuring accurate results for future queries.

This approach ensures that each event is handled efficiently, maintaining the correct number of influencing stations while providing accurate results.