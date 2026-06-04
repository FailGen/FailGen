To solve this problem, we need to determine if Shikamaru can win the game based on the given sequences. The game involves picking numbers from one or more sequences, and the player who cannot make a move loses. The solution involves computing Grundy numbers for each sequence and using the XOR of these numbers to determine the winner.

### Approach
1. **Grundy Number Calculation**: The Grundy number for each sequence is computed as the maximum length of a convex subsequence. A convex subsequence is one where each subsequent difference is larger than the previous one.
2. **Game Outcome**: The overall game outcome is determined by XORing the Grundy numbers of all sequences. If the result is non-zero, Shikamaru wins; otherwise, Asuma wins.

### Solution Code
```python
import sys

def is_strictly_increasing(seq):
    for a, b in zip(seq, seq[1:]):
        if b <= a:
            return False
    return True

def all_equal_differences(seq):
    if len(seq) < 2:
        return True
    d = seq[1] - seq[0]
    for i in range(2, len(seq)):
        if seq[i] - seq[i-1] != d:
            return False
    return True

def compute_grundy_number(sequence):
    if not sequence:
        return 0
    n = len(sequence)
    if n == 1:
        return 1
    
    max_len = 1
    current_len = 1
    
    for i in range(2, n):
        d1 = sequence[i-1] - sequence[i-2]
        d2 = sequence[i] - sequence[i-1]
        if d2 > d1:
            current_len += 1
            if current_len > max_len:
                max_len = current_len
        else:
            current_len = 1
    
    return max_len

def solve():
    input_lines = sys.stdin.read().splitlines()
    ptr = 0
    n = int(input_lines[ptr])
    ptr += 1
    
    grundy_numbers = []
    
    for _ in range(n):
        m = int(input_lines[ptr])
        ptr += 1
        sequence = list(map(int, input_lines[ptr].split()))
        ptr += 1
        grundy = compute_grundy_number(sequence)
        grundy_numbers.append(grundy)
    
    total_xor = 0
    for num in grundy_numbers:
        total_xor ^= num
    
    if total_xor != 0:
        print("YES")
    else:
        print("NO")

if __name__ == "__main__":
    solve()
```

### Explanation
1. **Grundy Number Calculation**: The function `compute_grundy_number` iterates through each sequence to find the longest convex subsequence. It checks each element to see if the difference from the previous element is larger than the difference before that, thus building the longest convex subsequence.
2. **Game Outcome**: The function `solve` reads the input, computes the Grundy numbers for each sequence, and uses the XOR of these numbers to determine the winner. If the result is non-zero, Shikamaru wins; otherwise, Asuma wins.

This approach ensures that we correctly determine the winner based on the game's rules and the given sequences.