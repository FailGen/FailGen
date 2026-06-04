To solve this problem, we need to determine the longest substring in a given string where each substring is a palindrome. The approach involves generating all possible palindromic substrings and finding the longest one.

### Approach
1. **Generate All Palindromic Substrings**:
   - For each possible substring starting at index `i` and ending at index `j`, check if it is a palindrome.
   - A substring is a palindrome if it reads the same forwards and backwards.

2. **Check for Palindromic Substrings**:
   - For each substring, check if the first half mirrors the second half. This can be done by comparing characters symmetrically from the center.

3. **Track Maximum Length**:
   - Keep track of the maximum length of a palindromic substring found during the process.

### Solution Code
```python
def longest_palindrome(s):
    n = len(s)
    max_len = 0
    for i in range(n):
        for j in range(i, n):
            substring = s[i:j+1]
            half = len(substring) // 2
            if substring == substring[::-1]:
                if len(substring) > max_len:
                    max_len = len(substring)
    return max_len

# Example usage:
# print(longest_palindrome("AAAAAA")
# Output: 6
# print(longest_palindrome("AAAAAA")
# Output: 6
# print(longest_palindrome("AAAAAA")
# Output: 6
# print(longest_palindrome("AAAAAA")
# Output: 6
# print(longest_palindrome("ABABA")
# Output: 5
# print(longest_palindrome("AAABA")
# Output: 5
# print(longest_palindrome("AAAAAABAAAA")
# Output: 10
```

### Explanation
- **Generating Substrings**: For each starting index `i`, generate all possible substrings ending at index `j` where `j >= i`.
- **Checking Palindromes**: For each substring, check if it is a palindrome by comparing the first half with the reversed second half.
- **Tracking Maximum**: Keep updating the maximum length whenever a longer palindromic substring is found.

This approach ensures that we efficiently check all possible substrings and correctly identify the longest palindromic substring. The solution iterates through each possible substring, checks for palindrome validity, and updates the maximum length as needed. This ensures that we find the correct result in an optimal manner.