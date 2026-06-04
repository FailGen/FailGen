To solve this problem, we need to determine the number of iterations required to sort a permutation using a specific algorithm. The algorithm alternates between comparing and swapping elements at odd and even indices in successive iterations. The goal is to distinguish between correct and incorrect outputs by defining conditions that must be met for the output to be valid.

### Approach
The this problem, the function `Strange_Sort()` processes the input array through a series of iterations, alternating between odd and even indices, until the array becomes sorted. The number of iterations required to sort the array is the output. 

To validate the output, we need to check if the output is consistent with the algorithm's behavior. Specifically, the output must be such that after applying the number of iterations specified, the array becomes sorted, and it wasn't sorted before that number of iterations.

### Solution Code
```python
import sys

def strange_sort():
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
            if iterations % 2 == 1:
                i = 0
                while i < n - 1:
                    if a[i] > a[i + 1]:
                        a[i], a[i + 1] = a[i + 1], a[i]
                    i += 2
            else:
                i = 1
                while i < n - 1:
                    if a[i] > a[i + 1]:
                        a[i], a[i + 1] = a[i + 1], a[i]
                    i += 2
            if a == sorted_a:
                print(iterations)
                break
            if iterations > 1000000:
                print(0)
                break
        
Strange_Sort()
```

### Explanation
The solution reads multiple test cases and processes each case individually. For each test case, it reads the permutation and checks if it is already sorted. If it is, the output is 0. Otherwise, it processes the array using the specified algorithm, counting the number of iterations until the array becomes sorted. The algorithm alternates between odd and even indices in each iteration, swapping elements as needed. The number of iterations required to sort the array is printed as the result. 

This approach ensures that we correctly count the iterations and validate the output against the expected behavior of the sorting algorithm.