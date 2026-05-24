from datetime import datetime
from bson import ObjectId

from .db import (
    tasks_collection,
    activity_log_collection
)


def update_task_status(
    task_id,
    new_status,
    updated_by
):

    # Find existing task
    existing_task = tasks_collection.find_one({
        "_id": ObjectId(task_id)
    })

    if not existing_task:

        return {
            "error": "Task not found"
        }

    old_status = existing_task["status"]

    # Update task status
    tasks_collection.update_one(
        {
            "_id": ObjectId(task_id)
        },
        {
            "$set": {
                "status": new_status,
                "updated_at": datetime.utcnow()
            }
        }
    )

    # Create activity log automatically
    activity_log = {

        "_id": ObjectId(),

        "task_id": existing_task["_id"],

        "sprint_id": existing_task["sprint_id"],

        "user_id": ObjectId(updated_by),

        "action": "status_changed",

        "old_value": old_status,

        "new_value": new_status,

        "timestamp": datetime.utcnow()
    }

    activity_log_collection.insert_one(activity_log)

    return {
        "message": "Task updated successfully",
        "old_status": old_status,
        "new_status": new_status
    }