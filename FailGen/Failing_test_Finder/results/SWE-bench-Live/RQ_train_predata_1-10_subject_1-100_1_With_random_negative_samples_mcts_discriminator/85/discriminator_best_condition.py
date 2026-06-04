**New Conditions:**

1. `all(prop in output["properties"] for prop in ["model_provider_id", "fields", "embeddings_fields", "completions_fields"])`
2. `"properties" in output and "$schema" in output and "$comment" in output`
3. `all(v.get("type") in ["string", "null"] for v in output["properties"].values()) and all(v.get("default") is None for v in output["properties"].values())`

**Explanation:**
1. Ensures the output includes all default fields.
2. Verifies the output schema includes necessary metadata.
3. Checks that all properties have valid types and defaults, maintaining the schema structure.