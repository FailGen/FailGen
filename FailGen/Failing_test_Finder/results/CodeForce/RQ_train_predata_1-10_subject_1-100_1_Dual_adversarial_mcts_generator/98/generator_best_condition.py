To solve this problem, we need to determine the winner of a game involving multiple sequences of increasing numbers. The game is played by two players who take turns picking numbers from these sequences according to specific rules. The player who cannot make a valid move loses. The solution involves computing Grundy numbers for each sequence and using these numbers to determine the winner.

### Approach
1. **Grundy Number Calculation**: The Grundy number for each sequence is the length of the longest convex subsequence. A convex subsequence is defined as one where each consecutive difference is strictly increasing.
2. **XOR Operation**: The outcome of the game is determined by the XOR of the Grundy numbers of all sequences. If the result is non-zero, the first player wins; otherwise, the second player wins.

### Solution Code
```python
import sys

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
1. **Grundy Number Calculation**: The function `compute_grundy_number` calculates the longest convex subsequence for each given sequence. It iterates through the sequence, tracking the longest subsequence where each consecutive difference is strictly increasing.
2. **XOR Operation**: The main function reads input, computes the Grundy numbers for each sequence, and then uses the XOR operation on these numbers to determine the game's outcome. If the XOR result is non-zero, the first player wins ("YES"); otherwise, the second player wins ("NO").

This approach ensures that we efficiently determine the winner by leveraging properties of combinatorial game theory and XOR operations.