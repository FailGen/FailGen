To solve this problem, we need to determine if there exists a valid sequence of cupboard heights that matches the remembered differences between the tallest and shortest cupboards for each triplet. The solution must verify the correctness of the output based on given constraints.

### Approach
The approach involves checking two main conditions:
1. **Validity of Differences**: For every triplet of cupboards, the difference between the tallest and shortest must match the remembered value. This is inherently checked by constructing the sequence and verifying each triplet.
2. **Consistency of Differences**: For each triplet starting from the third one, the difference must not exceed the sum of the two preceding differences. This ensures that the sequence can be constructed without violating the constraints.

### Solution Code
```python
n, C = map(int, input().split())
w = list(map(int, input().split()))

if n == 3:
    print("YES")
    print(0, w[0], 0)
    exit()

# Check the necessary condition for the w list
valid = True
for i in range(2, len(w)):
    if w[i] > w[i-1] + w[i-2]:
        valid = False
        break

if not valid:
    print("NO")
    exit()

# Construct the sequence
h = [0] * n
h[1] = w[0]

for i in range(2, n):
    h[i] = h[i-2]
    current_max = max(h[i-2], h[i-1], h[i])
    current_min = min(h[i-2], h[i-1], h[i])
    if current_max - current_min != w[i-2]:
        # Try to adjust h[i]
        for delta in [h[i-2] + w[i-2], h[i-2] - w[i-2], h[i-1] + w[i-2], h[i-1] - w[i-2]]:
            h[i] = delta
            current_max = max(h[i-2], h[i-1], h[i])
            current_min = min(h[i-2], h[i-1], h[i])
            if current_max - current_min == w[i-2]:
                break
        else:
            valid = False
            break

if not valid:
    print("NO")
else:
    # Verify all triplets
    for i in range(n - 2):
        current_max = max(h[i], h[i+1], h[i+2])
        current_min = min(h[i], h[i+1], h[i+2])
        if current_max - current_min != w[i]:
            valid = False
            break

    if not valid:
        print("NO")
    else:
        print("YES")
        print(' '.join(map(str, h)))
```

### Explanation
1. **Validity Check**: The code first checks if the given differences `w` are valid by ensuring that each difference from the third one does not exceed the sum of the two preceding differences. This helps in quickly identifying invalid cases.
2. **Sequence Construction**: The sequence of heights is constructed by starting with the first two values and iteratively adjusting each subsequent value to maintain the required differences. Adjustments are made by either adding or subtracting the current difference from the previous values.
3. **Verification**: After constructing the sequence, each triplet is checked to ensure it meets the required difference. If any triplet fails this check, the sequence is deemed invalid.

This approach ensures that the solution is both efficient and correct, covering all edge cases and constraints provided.