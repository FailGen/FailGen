```python
New Conditions:
1. The output string matches the price tag format defined by the regex: `re.fullmatch(r"\d{1,3}(?:\s\d{3})*,\d{2}\sр\.", output)`
2. The output string does not contain any newline or carriage return characters: `'\n' not in output and '\r' not in output`

Explanation:
1. The first condition ensures the output strictly follows the Russian price tag format, including correct use of commas as thousand separators, exactly two decimal places, and proper ending with " р.".
2. The second condition prevents any unintended formatting issues such as extra lines or carriage returns, ensuring the output is clean and consistent.
```