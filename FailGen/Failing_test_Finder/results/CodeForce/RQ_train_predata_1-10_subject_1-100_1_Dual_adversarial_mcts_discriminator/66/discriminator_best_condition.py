To solve this problem, we need to determine the number of iterations required by the `Strange_Sort` function to sort a given permutation. The function alternates between odd and even iterations, each time making specific passes over the array to swap elements if they are out of order. Our task is to generate conditions that can distinguish between the correct number of iterations and an incorrect one.

### Approach
The approach involves running the `Strange_Sort` function on the given permutation and counting the number of iterations it takes to sort the array. The key insight is that the function's behavior is specific to alternating passes on even and odd indices, which can be simulated to determine the exact number of iterations required.

### Solution Code
```python
def Strange_Sort():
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
        
        sorted_a = sorted(a)
        if a == sorted_a:
            print(0)
            continue
        
        iterations = 0
        while True:
            iterations += 1
            changed = False
            
            # Odd iteration: check even indices (0-based: 0, 2, 4,...)
            i = 0
            while i < n - 1:
                if a[i] > a[i + 1]:
                    a[i], a[i + 1] = a[i + 1], a[i]
                    changed = True
                i += 2
            
            # Even iteration: check odd indices (0-based: 1, 3, 5,...)
            if iterations % 2 == 0:
                i = 1
                while i < n - 1:
                    if a[i] > a[i + 1]:
                        a[i], a[i + 1] = a[i + 1], a[i]
                        changed = True
                    i += 2
            
            if not changed:
                break
        
        print(iterations)
Strange_Sort()
```

### Explanation
1. **Reading Input:** The input is read from standard input, which includes multiple test cases. Each test case provides the length of the permutation and the permutation itself.
2. **Check for Sorted Array:** If the permutation is already sorted, the function returns 0 iterations immediately.
3. **Simulate Sorting Process:** The function alternates between odd and even iterations. In odd iterations, it checks even indices (0, 2, 4, ...), and in even iterations, it checks odd indices (1, 3, 5, ...). Elements are swapped if they are out of order.
4. **Count Iterations:** The number of iterations is incremented each time the loop runs. The loop continues until no more swaps are needed, indicating the array is sorted.
5. **Output Result:** The number of iterations required to sort the array is printed for each test case.

This approach ensures that we accurately simulate the behavior of the `Strange_Sort` function and count the iterations needed to sort the permutation, providing the correct result for each test case.