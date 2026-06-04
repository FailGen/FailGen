**New Test Case:**

**Strategy for creating plausible errors:**  
Use off-by-one errors in list indexing to slightly alter the triplet counts while keeping the overall output plausible.

**What correctness property to violate:**  
Maintain the same output length while subtly altering individual triplet counts.

**New Incorrect Output:**  
3  
0  
2  

**Rationale:**  
This output appears correct at first glance but subtly violates the triplet count logic by adjusting individual values in a way that the sum remains the same, challenging common validation checks.