**New Conditions:**

1. `path.startswith("Resources") and len(path) >= 3 and path[2] == "Properties"`
2. `path.startswith("Parameters") and len(path) >= 3 and path[-1] == "Default"`

**Explanation:**

- **Condition 1:** Ensures that if the path starts with 'Resources', it has at least three elements with the third being 'Properties', indicating it's a valid Resource/Properties path.
- **Condition 2:** Ensures that if the path starts with 'Parameters', it has at least three elements with the last being 'Default', indicating it's a valid Parameter/Default path.

These conditions validate the correct usage of dynamic references by checking the structure of the path against valid locations.