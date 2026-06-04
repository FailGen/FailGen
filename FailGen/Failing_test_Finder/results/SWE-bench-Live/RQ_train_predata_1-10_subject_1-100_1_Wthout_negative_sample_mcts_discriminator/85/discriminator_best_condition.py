**New Conditions:**

1. `output["title"] == "Jupyter AI Config Schema"`  
   - The output must include the correct title to validate proper schema structure.

2. `"properties"` in output and len(output["properties"]) > 0  
   - The output must include the "properties" key with at least one property to validate schema presence.

3. `"model_provider_id"` in output["properties"]  
   - The "model_provider_id" property must be present in the properties to validate required field inclusion.

4. `"fields"` in output["properties"]["model_provider_id"]  
   - The "fields" property must be present under model_provider_id to validate nested structure.

5. `"embeddings_fields"` in output["properties"]["model_provider_id"]  
   - The "embeddings_fields" property must be present under model_provider_id to validate nested structure.

6. `"completions_fields"` in output["properties"]["model_provider_id"]  
   - The "completions_fields" property must be present under model_provider_id to validate nested structure.

**Explanation:**
These conditions ensure that:
- The output schema includes the correct title and structure.
- All required fields (model_provider_id, fields, embeddings_fields, completions_fields) are present and properly nested within the model_provider_id.
- The output schema maintains the correct inheritance and properties from the default schema while preserving any custom fields from the existing schema.