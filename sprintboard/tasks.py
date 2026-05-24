from datetime import datetime, timedelta

from celery import shared_task

from .db import tasks_collection


@shared_task
def check_stale_tasks():

    stale_time = datetime.utcnow() - timedelta(days=3)

    stale_tasks = list(tasks_collection.find({

        "status": {
            "$in": [
                "todo",
                "in_progress"
            ]
        },

        "updated_at": {
            "$lt": stale_time
        }
    }))

    print("\n===== STALE TASK CHECK =====")

    print(f"Found {len(stale_tasks)} stale tasks")

    for task in stale_tasks:

        print(
            f"STALE TASK: {task['title']} "
            f"| Status: {task['status']}"
        )

    return f"{len(stale_tasks)} stale tasks found"