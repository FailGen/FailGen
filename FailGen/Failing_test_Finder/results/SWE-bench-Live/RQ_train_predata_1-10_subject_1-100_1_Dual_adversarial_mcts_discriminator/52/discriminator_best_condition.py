```python
New Conditions:
1. isinstance(output, dict) and 'os' in output and 'arch' in output and 'build_type' in output and 'compiler' in output
2. all(isinstance(v, list) and 'ANY' in v for v in [output['os'], output['arch'], output['build_type']])
3. output['compiler'] is a dict and 'version' in output['compiler'] and isinstance(output['compiler']['version'], list) and 'ANY' in output['compiler']['version']
4. len(output['version']) > 0 and all(isinstance(v, str) for v in output['version'])

Explanation:
1. Ensures the output is a dictionary with the required keys
2. Verifies that leaf settings ('os', 'arch', 'build_type') are lists ending with "ANY"
3. Checks that the 'compiler' setting is properly structured with a 'version' list ending with "ANY"
4. Verifies that the 'version' list contains at least one element and all elements are strings

These conditions ensure that only outputs with the correct structure and format pass, while incorrect outputs that deviate in these aspects are rejected.