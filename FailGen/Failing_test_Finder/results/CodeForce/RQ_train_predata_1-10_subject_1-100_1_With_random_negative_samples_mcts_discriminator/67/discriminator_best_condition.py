To solve this problem, we need to determine the longest increasing subsequence (LIS) of a given permutation of integers. The LIS is a classic problem in computer science that can be efficiently solved using a method involving patience sorting, which maintains the LIS in a greedy manner.

### Approach
The approach to solve this problem involves the following steps:

1. **Understanding the Problem**: The problem involves finding the longest increasing subsequence (LIS) of a permutation of integers. The LIS is the longest sequence of integers in the permutation such that each integer is larger than the previous one.

2. **Approach**: The optimal approach to find the LIS efficiently is by using a method that involves maintaining a list of the smallest possible tail values for increasing subsequences of various lengths. This method ensures that we can determine the length of the LIS in O(n log n) time complexity.

3. **Algorithm**:
   - Initialize an empty list to keep track of the smallest tail values for increasing subsequences.
   - For each number in the permutation:
     - Use binary search to find the position in the list where the number can replace the current element to potentially form a longer subsequence.
     - If the number is larger than all elements in the list, append it to the list.
     - Otherwise, replace the smallest element in the list that is greater than the current number with the current number.
   - The length of the list at the end of the iteration gives the length of the LIS.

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
        a = list(map(int, input[ptr:ptr+n]))
        ptr += n
        
        # Compute LIS
        tails = []
        for num in a:
            idx = bisect.bisect_left(tails, num)
            if idx == len(tails):
                tails.append(num)
            else:
                tails[idx] = num
        print(len(tails))

if __name__ == "__main__":
    solve()
```

### Explanation
- **Reading Input**: The input is read in one go for efficiency, especially given the constraints.
- **Processing Each Test Case**: For each test case, we read the permutation and compute the LIS.
- **Computing LIS**: Using binary search to maintain the smallest possible tail values for increasing subsequences, we efficiently determine the length of the LIS for each permutation.

This approach ensures that we handle the problem efficiently even for the upper limits of the input constraints. The use of binary search within the patience sorting method helps keep the time complexity manageable, making the solution both optimal and scalable.