To distinguish correct outputs from incorrect ones, the key condition is that every triplet of consecutive elements in the output must have a maximum minus minimum equal to the corresponding value in the input.

**Step-by-Step Explanation:**

1. **Check Each Triplet:** For each triplet of consecutive elements in the output, compute the maximum and minimum values. The difference between these values must match the corresponding value in the input list.

2. **Validation:** If all triplets satisfy this condition, the output is correct. If any triplet fails this check, the output is incorrect.

**Conditions:**

1. For all i from 0 to n-3, the difference between the maximum and minimum of the triplet (h[i], h[i+1], h[i+2]) must equal w[i].

**Explanation:**

- This condition ensures that the output sequence correctly reflects the differences specified in the input. If any triplet fails this check, it indicates an inconsistency with the input constraints, thus validating the output's correctness or identifying it as incorrect.