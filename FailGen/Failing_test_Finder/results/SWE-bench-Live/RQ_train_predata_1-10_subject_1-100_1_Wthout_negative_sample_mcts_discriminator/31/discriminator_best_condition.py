To distinguish correct outputs from incorrect ones, we need to verify that the output string follows a specific structure. Here are the conditions:

1. The output must consist of exactly four lines.
2. The first line must be "Available test inputs:".
3. The second line must be "1. namedtuple_partialmethod".
4. The third line must be "2. orderedcounter_repr".
5. The fourth line must start with "3. normal_namedtuple" and end with "Enter test input: ".

These conditions ensure that the output is structured correctly, matching the expected format for the test cases.

**Answer:**

New Conditions:
1. len(output.split('\n')) == 4
2. output.startswith('Available test inputs:')
3. output.split('\n')[1] == '1. namedtuple_partialmethod'
4. output.split('\n')[2] == '2. orderedcounter_repr'
5. output.split('\n')[3].startswith('3. normal_namedtuple') and output.split('\n')[3].endswith('Enter test input: ')

Explanation:
- These conditions ensure the output string has four lines with specific content. The first line identifies the structure, the next three lines list the test cases, and the last line provides the input prompt.