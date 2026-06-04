To distinguish between correct and incorrect outputs, we need to ensure that the output adheres to the specified conditions based on the configuration. The correct output should not have any errors for parameters allowed by the configuration, while it should have errors for parameters not allowed.

Here are the conditions:

1. **Region Check**: If the region is allowed, there should be no messages starting with "Region in Resource ...". If the region is not allowed, there must be at least one such message.
2. **Partition Check**: Similarly, if the partition is allowed, there should be no "Partition in Resource ..." messages. If it's not allowed, at least one message must exist.
3. **AccountId Check**: For account ID, if allowed, no "ARN in Resource ..." messages should be present. If not allowed, at least one message must exist.

These conditions ensure that the output is correct when all allowed parameters have no errors and incorrect when required parameters have errors.

```python
correct_output = (
    ((config['region'] and not any(msg.startswith('Region in Resource ') for msg in output)) or
     (not config['region'] and any(msg.startswith('Region in Resource ') for msg in output))) and
    ((config['partition'] and not any(msg.startswith('Partition in Resource ') for msg in output)) or
     (not config['partition'] and any(msg.startswith('Partition in Resource ') for msg in output))) and
    ((config['accountId'] and not any(msg.startswith('ARN in Resource ') for msg in output)) or
     (not config['accountId'] and any(msg.startswith('ARN in Resource ') for msg in output)))
)
```