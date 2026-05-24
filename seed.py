from datetime import datetime, timedelta
from bson import ObjectId

from sprintboard.db import (
    users_collection,
    sprints_collection,
    tasks_collection,
    activity_log_collection
)

# Clear old data
users_collection.delete_many({})
sprints_collection.delete_many({})
tasks_collection.delete_many({})
activity_log_collection.delete_many({})

print("Old collections cleared")

# -------------------------
# USERS
# -------------------------

users = [
    {
        "_id": ObjectId(),
        "username": "ishika",
        "email": "ishika@example.com",
        "password_hash": "hashed_password",
        "github_handle": "ishika-dev",
        "role": "admin",
        "joined_at": datetime.utcnow()
    },
    {
        "_id": ObjectId(),
        "username": "rahul",
        "email": "rahul@example.com",
        "password_hash": "hashed_password",
        "github_handle": "rahul-dev",
        "role": "member",
        "joined_at": datetime.utcnow()
    },
    {
        "_id": ObjectId(),
        "username": "priya",
        "email": "priya@example.com",
        "password_hash": "hashed_password",
        "github_handle": "priya-dev",
        "role": "member",
        "joined_at": datetime.utcnow()
    },
    {
        "_id": ObjectId(),
        "username": "aman",
        "email": "aman@example.com",
        "password_hash": "hashed_password",
        "github_handle": "aman-dev",
        "role": "member",
        "joined_at": datetime.utcnow()
    }
]

users_collection.insert_many(users)

print("Users inserted")

# -------------------------
# SPRINTS
# -------------------------

active_sprint_id = ObjectId()
closed_sprint_id = ObjectId()

sprints = [
    {
        "_id": active_sprint_id,
        "title": "Realtime Collaboration Sprint",
        "repo_name": "live-sprint-ishika",
        "start_date": datetime.utcnow(),
        "end_date": datetime.utcnow() + timedelta(days=14),
        "status": "active",
        "team_members": [user["_id"] for user in users],
        "created_by": users[0]["_id"]
    },
    {
        "_id": closed_sprint_id,
        "title": "Authentication Module Sprint",
        "repo_name": "auth-service",
        "start_date": datetime.utcnow() - timedelta(days=30),
        "end_date": datetime.utcnow() - timedelta(days=15),
        "status": "closed",
        "team_members": [users[1]["_id"], users[2]["_id"]],
        "created_by": users[1]["_id"]
    }
]

sprints_collection.insert_many(sprints)

print("Sprints inserted")

# -------------------------
# TASKS
# -------------------------

tasks = []

statuses = ["todo", "in_progress", "done", "blocked"]

for i in range(10):

    sprint_id = active_sprint_id if i < 6 else closed_sprint_id

    assigned_user = users[i % 4]

    task = {
        "_id": ObjectId(),
        "sprint_id": sprint_id,
        "title": f"Task {i+1}",
        "description": f"Description for task {i+1}",
        "assignee_id": assigned_user["_id"],
        "status": statuses[i % 4],
        "priority": (i % 5) + 1,
        "tags": ["backend", "api"] if i % 2 == 0 else ["redis", "websocket"],
        "created_at": datetime.utcnow() - timedelta(days=i),
        "updated_at": datetime.utcnow()
    }

    tasks.append(task)

tasks_collection.insert_many(tasks)

print("Tasks inserted")

# -------------------------
# ACTIVITY LOGS
# -------------------------

activity_logs = []

for i, task in enumerate(tasks):

    created_log = {
        "_id": ObjectId(),
        "task_id": task["_id"],
        "sprint_id": task["sprint_id"],
        "user_id": task["assignee_id"],
        "action": "created",
        "old_value": None,
        "new_value": "todo",
        "timestamp": task["created_at"]
    }

    activity_logs.append(created_log)

    updated_log = {
        "_id": ObjectId(),
        "task_id": task["_id"],
        "sprint_id": task["sprint_id"],
        "user_id": task["assignee_id"],
        "action": "status_changed",
        "old_value": "todo",
        "new_value": task["status"],
        "timestamp": task["created_at"] + timedelta(hours=5)
    }

    activity_logs.append(updated_log)

activity_log_collection.insert_many(activity_logs)

print("Activity logs inserted")

print("Database seeded successfully")