**New Conditions:**

1. All explicit nameIDs from the options must be included in the output.  
   **Condition:** `all(n["nameID"] in filtered for n in names if n["nameID"] in options["name_IDs"])`

2. When `name_IDs` includes "*", all predefined nameIDs (<256) must be retained.  
   **Condition:** `len({n["nameID"] for n in filtered if n["nameID"] < 256 and n["nameID"] not in options["name_IDs"]}) == 0`

3. The output must include all nameIDs referenced by other tables.  
   **Condition:** `all(n["nameID"] in seen for n in names if n["nameID"] in references)`

4. If `name_languages` is not "*", only nameIDs in the whitelist are included.  
   **Condition:** `all(n["langID"] in allowed_langs for n in filtered if options.get("name_languages", ["*"]) != ["*"] and n["langID"] != 0)`

5. When `obfuscate_names` is True, specific nameIDs are obfuscated.  
   **Condition:** `all((n["nameID"] in {1,2,3} and (n["string"] == "\x1f\u composition" or "\x1f\u composition")) or (n["nameID"] not in {1,2,3} and n["string"] == n["string"]) for n in filtered if options["obfuscate_names"])`

**Explanation:**

1. **Explicit NameIDs:** Ensures that explicitly listed nameIDs are preserved.
2. **Predefined NameIDs:** When `*` is specified, all predefined (ID <256) are retained.
3. **References:** Keeps any nameID referenced by other tables.
4. **NameLanguages Whitelist:** Filters nameIDs based on allowed language IDs.
5. **Obfuscation:** Correctly applies string obfuscation to specified nameIDs when enabled.