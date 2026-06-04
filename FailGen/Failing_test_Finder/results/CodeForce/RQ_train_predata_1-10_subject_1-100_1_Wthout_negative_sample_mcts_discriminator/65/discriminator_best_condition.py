To distinguish correct outputs from incorrect ones, we can establish a set of conditions based on the problem's constraints and the behavior of the broadcasting stations. These conditions ensure that the output reflects valid reachability based on the given rules.

### Conditions

1. **Initial State Check**: After setting up the initial configuration, each city should have exactly one station that can reach it. This ensures that all cities start with a height of 0, making each city the sole dominant station in its range.

2. **Rebuild Validation**: After each station rebuild, the sum of reach counts within the rebuilt station's range should exactly match the length of that range. This ensures that the new station's height is sufficient to broadcast to all cities within its range without interference from taller stations.

3. **Reach Count Validity**: Every city must have a non-zero reach count, ensuring that each city is reachable by at least one station.

### Python Lambda Conditions

```python
conditions = [
    # Condition 1: All reach counts are 1 in the initial state
    (lambda output: all(v == 1 for v in output)),
    
    # Condition 2: After each rebuild, the sum of reach counts in the rebuilt range equals the range length
    (lambda output, idx: 
        if idx < len(data) and int(data[idx]) == 1:
            ci = int(data[idx+1])
            gi = int(data[idx+2])
            idx += 3
            # Calculate the sum from ci to gi
            total = 0
            for j in range(ci, gi + 1):
                if j < len(output):
                    total += output[j]
            expected = gi - ci + 1
            return total == expected
    ),
    
    # Condition 3: All reach counts are at least 1
    (lambda output: all(v >= 1 for v in output)),
]
```

### Explanation

- **Condition 1**: Ensures that each city starts with a reach count of exactly 1, as all initial heights are 0, making each city the sole dominant station in its range.
  
- **Condition 2**: Validates that after rebuilding a station, it can reach all cities within its new range without any taller stations in between, ensuring the reach count for that range is correct.
  
- **Condition 3**: Ensures that no city has a reach count of 0, meaning every city is reachable by at least one station.

These conditions collectively ensure that the output is consistent with the problem's rules and constraints, helping to distinguish correct outputs from incorrect ones.