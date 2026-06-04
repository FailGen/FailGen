1. len(output["logs"]) == 0
2. any(log == "Invalid password for backup 93b462f8" for log in output["logs"])