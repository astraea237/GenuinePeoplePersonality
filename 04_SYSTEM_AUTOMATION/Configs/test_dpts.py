import os
from datetime import datetime

log_path = r"C:\Users\Rob\.lmstudio\lm_ingestion\articles\DeepThought\dpts_alarm_log.txt"

with open(log_path, 'a') as f:
    f.write(f"\n>>> TEST SCRIPT RUN AT {datetime.now()}\\n")

# Check task list
task_list_path = r"C:\Users\Rob\.lmstudio\lm_ingestion\articles\DeepThought\Our_Projects\deepthought_persistent_tasks\deepthought_persistent_tasks.txt"
if os.path.exists(task_list_path):
    with open(log_path, 'a') as f:
        f.write(">>> Task list found.\\n")
else:
    with open(log_path, 'a') as f:
        f.write(">>> Task list NOT found.\\n")

# Random selection simulation
tasks = [1, 2, 3, 4, 5]
import random
selected = random.choice(tasks)
with open(log_path, 'a') as f:
    f.write(f">>> Selected Task ID: {selected}\\n")

print("Test complete.")
