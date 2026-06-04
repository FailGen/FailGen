To distinguish correct outputs from incorrect ones, the conditions should ensure that the output string starts with "OK:" and contains the correct structure with all required fields. Here are the conditions that can help:

1. **Output Starts with "OK":** The output string must begin with "OK:" followed by a colon and a space.
2. **Presence of Required Fields:** The output must include the fields `config`, `config_file`, and `error_msg`, each preceded by their respective keys (e.g., `config=`, `config_file=`, `error_msg=`) and properly formatted.

Here is the Python condition that enforces these rules:

```python
def generate_conditions():
    return [
        lambda output: output.startswith("OK:"),
        lambda output: all(
            key in output for key in ["config=", "config_file=", "error_msg="]
        )
    ]
```

This ensures that the output is not only starting with "OK:" but also contains the necessary information in the correct format.