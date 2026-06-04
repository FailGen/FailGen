**New Test Case:**
- New Input: `['5\n1 3 2 1 2\n3\n1 5 5\n2 4 5\n3 3 1']`
- New Correct Output: `15\n11\n0\n`

**Incorrect Output:**
```
16\n12\n0
```

**Rationale:**  
The incorrect output is a slight modification of the correct outputs, where the first query's result is increased by 1 and the second query's result is decreased by 1. This subtle change keeps the outputs close to the correct values but introduces a small discrepancy that would challenge a discriminator to detect without a deep understanding of the problem's nuances. The third output remains unchanged as it is correct.