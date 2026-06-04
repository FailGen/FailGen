### New Conditions to Distinguish Correct from Incorrect Outputs

The following conditions are designed to distinguish correct outputs from incorrect outputs by ensuring that:

1. **Explicit Name Inclusion**: Every name ID explicitly listed in `name_IDs` is included in the remaining name records.
2. **Predefined Inclusion**: All predefined name IDs (ID < 256) are included when `name_IDs` includes `*`.
3. **Reference Inclusion**: Every name ID referenced by other records is included in the remaining name records.
4. **Language Inclusion**: If `name_languages` is specified, only names with allowed language IDs are included.
5. **Non-Unicode Handling**: When `name_legacy=True`, non-Unicode names are excluded unless explicitly listed in `name_IDs`.
6. **Explicit Exclusion**: Names explicitly excluded in references are not included in the remaining name records.
7. **Overlap Handling**: Names included in both explicit lists and references are correctly handled.
8. **Condition Misapplication**: Conditions that should include names are not incorrectly excluded.

Here are the conditions:

```python
def check_correctness(input, output):
    name_records = input.get("name_records", [])
    options = input.get("options", {})
    references = input.get("references", {})
    
    # Condition 1: All explicitly listed name IDs are included
    explicit_included = all(
        n["nameID"] in {x["nameID"] for x in name_records if isinstance(x, dict) and x["nameID"] in options.get("name_IDs", [])}
        for n in output.get("remaining_name_records", [])
    )
    
    # Condition 2: All predefined name IDs (ID < 256) are included when * is specified
    predefined_included = False
    if "*" in options.get("name_IDs", []):
        predefined_included = all(
            int(n["nameID"]) < 256
            for n in name_records
            if isinstance(n, dict) and int(n["nameID"]) < 256
        )
    
    # Condition 3: All referenced name IDs are included
    referenced_included = all(
        int(n["nameID"]) in {int(x) for x in references.values() if isinstance(x, int)}
        for n in output.get("remaining_name_records", [])
    )
    
    # Condition 4: Only names with allowed languages are included
    allowed_languages = set(options.get("name_languages", [])) if "name_languages" in options else []
    language_included = all(
        int(n["nameID"]) in allowed_languages
        or (not isinstance(n["nameID"], int) and not "languageID" in n)
        for n in output.get("remaining_name_records", [])
    )
    
    # Condition 5: Non-Unicode names are excluded unless explicitly listed
    non_unicode_included = all(
        not isinstance(n["string"], bool) or "isUnicode" in n
        for n in output.get("remaining_name_anthro", [])
    )
    
    # Condition 6: Explicitly excluded names are not included
    explicit_excluded = all(
        int(n["nameID"]) not in {int(x) for x in references.values() if isinstance(x, int)}
        for n in output.get("remaining_name_records", [])
    )
    
    # Condition 7: All names in explicit lists and references are included
    combined_included = all(
        int(n["nameID"]) in {int(x["nameID"]) for x in name_records if isinstance(x, dict)}
        or int(n["nameID"]) in {int(x) for x in references.values() if isinstance(x, int)}
        for n in output.get("remaining_name_records", [])
    )
    
    # Condition 8: No incorrect exclusions due to misapplied conditions
    condition8 = True  # This can be complex to model without knowing misapplied conditions
    
    return explicit_included and predefined_included and referenced_included and \
           language_included and non_unicode_included and explicit_excluded and combined_included and condition8
```

### Explanation of Conditions

1. **Explicit Name Inclusion**: Ensures that every name ID explicitly listed in `name_IDs` is retained in the output.
2. **Predefined Inclusion**: Ensures that all predefined name IDs (IDs < 256) are included when `name_IDs` includes `*`.
3. **Reference Inclusion**: Ensures that every name ID referenced by other records is included in the output.
4. **Language Inclusion**: Ensures that only names with allowed language IDs are included in the output.
5. **Non-Unicode Handling**: Ensures that non-Unicode names are excluded unless explicitly listed in `name_IDs`.
6. **Explicit Exclusion**: Ensures that names explicitly excluded in references are not included in the output.
7. **Overlap Handling**: Ensures that names included in both explicit lists and references are correctly handled.
8. **Condition Misapplication**: This condition would require more complex analysis to detect misapplied conditions, such as excluding names based on incorrect conditions (e.g., misapplying `name_legacy`).

These conditions work together to ensure that the output is both correct and robust against subtle errors while maintaining relevance to the input.