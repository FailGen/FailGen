To solve this problem, we need to determine the number of fights between ninjas based on their names. Each fight occurs between two ninjas if their names meet specific substring and inclusion criteria.

### Approach
1. **Sort the Names**: First, we sort the list of names by their length in descending order. This helps us efficiently check for substring conditions as we process each name.
2. **Check Fights**: For each pair of names (i, j) where i < j:
   - Ensure the name at position j (sj) is a substring of the name at position i (si).
   - Check if there exists any other name k (where i < k < j) such that sj is a substring of sk and sk is a substring of si. If such a k exists, the pair (i, j) is invalid.
3. **Count Valid Fights**: Count the number of valid pairs that meet the conditions.

### Solution Code
```python
import sys

def solve():
    n = int(sys.stdin.readline())
    names = [sys.stdin.readline().strip() for _ in range(n)]
    
    # Sort names by decreasing length to check longer names first
    names.sort(key=lambda x: -len(x))
    
    count = 0
    
    for i in range(n):
        for j in range(i + 1, n):
            if len(names[j]) < len(names[i]) and names[j] in names[i]:
                valid = True
                # Check all k between i+1 and j-1
                for k in range(i + 1, j):
                    if names[j] in names[k] and names[k] in names[i]:
                        valid = False
                        break
                if valid:
                    count += 1
    print(count)

if __name__ == "__main__":
    solve()
```

### Explanation
- **Sorting**: By sorting the names in descending order of their length, we ensure that when we check if a name sj is a substring of si, we only need to check the first occurrence of sj in si if sj is longer than si.
- **Substring Check**: For each pair (i, j), we check if sj is a substring of si. If it is, we then check all intermediate names to ensure there is no k such that sj is a substring of sk and sk is a substring of si.
- **Efficiency**: The sorting step ensures that we only need to check the necessary names, making the solution efficient even for larger inputs.

This approach ensures that we correctly count the number of valid fights based on the given criteria, efficiently handling the constraints and providing the correct result.