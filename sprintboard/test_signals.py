from db import tasks_collection
from signals import update_task_status

# Get one task
task = tasks_collection.find_one()

print("\nOLD TASK STATUS:")
print(task["status"])

result = update_task_status(
    task_id=str(task["_id"]),
    new_status="done",
    updated_by=str(task["assignee_id"])
)

print("\nUPDATE RESULT:")
print(result)

updated_task = tasks_collection.find_one({
    "_id": task["_id"]
})

print("\nNEW TASK STATUS:")
print(updated_task["status"])