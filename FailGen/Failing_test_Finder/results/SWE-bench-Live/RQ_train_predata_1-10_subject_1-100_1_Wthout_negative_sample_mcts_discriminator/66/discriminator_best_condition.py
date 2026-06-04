New Conditions:
1. For each variable, all set operations must appear before any append operations.
2. For each variable, the order of set operations in the output matches the input order.
3. For each variable, the order of append operations in the output matches the input order.
4. For each variable, no append operation appears before a set operation.

Explanation: These conditions ensure that the output strictly follows the precedence and order rules defined in the requirements. The first condition ensures that set operations (with '=') come before append operations (with '+='). The second and third conditions ensure that the relative order of operations within each type is preserved. The fourth condition prevents append operations from appearing before set operations for the same variable, maintaining the required precedence.