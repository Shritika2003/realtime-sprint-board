from cache import (
    get_cache,
    set_cache
)
from db import sprints_collection


def sprint_velocity_report():

    cache_key = "sprint_velocity_report"

    cached_data = get_cache(cache_key)

    if cached_data:

        return cached_data

    pipeline = [

        # Join tasks with each sprint
        {
            "$lookup": {
                "from": "tasks",
                "localField": "_id",
                "foreignField": "sprint_id",
                "as": "tasks"
            }
        },

        # Find top contributor using nested aggregation
        {
            "$lookup": {
                "from": "tasks",
                "let": {
                    "sprintId": "$_id"
                },
                "pipeline": [

                    # Match tasks belonging to current sprint
                    {
                        "$match": {
                            "$expr": {
                                "$and": [
                                    {
                                        "$eq": [
                                            "$sprint_id",
                                            "$$sprintId"
                                        ]
                                    },
                                    {
                                        "$eq": [
                                            "$status",
                                            "done"
                                        ]
                                    }
                                ]
                            }
                        }
                    },

                    # Count completed tasks per assignee
                    {
                        "$group": {
                            "_id": "$assignee_id",
                            "completed_count": {
                                "$sum": 1
                            }
                        }
                    },

                    # Sort highest completed first
                    {
                        "$sort": {
                            "completed_count": -1
                        }
                    },

                    # Get only top contributor
                    {
                        "$limit": 1
                    },

                    # Join users collection
                    {
                        "$lookup": {
                            "from": "users",
                            "localField": "_id",
                            "foreignField": "_id",
                            "as": "user"
                        }
                    },

                    {
                        "$unwind": "$user"
                    },

                    # Final contributor output
                    {
                        "$project": {
                            "_id": 0,
                            "username": "$user.username",
                            "completed_count": 1
                        }
                    }

                ],
                "as": "top_contributor_data"
            }
        },

        # Main analytics projection
        {
            "$project": {

                "_id": 0,

                "sprint_title": "$title",

                "total_tasks": {
                    "$size": "$tasks"
                },

                "completed": {
                    "$size": {
                        "$filter": {
                            "input": "$tasks",
                            "as": "task",
                            "cond": {
                                "$eq": [
                                    "$$task.status",
                                    "done"
                                ]
                            }
                        }
                    }
                },

                "blocked": {
                    "$size": {
                        "$filter": {
                            "input": "$tasks",
                            "as": "task",
                            "cond": {
                                "$eq": [
                                    "$$task.status",
                                    "blocked"
                                ]
                            }
                        }
                    }
                },

                "avg_priority_completed": {
                    "$avg": {
                        "$map": {
                            "input": {
                                "$filter": {
                                    "input": "$tasks",
                                    "as": "task",
                                    "cond": {
                                        "$eq": [
                                            "$$task.status",
                                            "done"
                                        ]
                                    }
                                }
                            },
                            "as": "completed_task",
                            "in": "$$completed_task.priority"
                        }
                    }
                },

                "top_contributor": {
                    "$arrayElemAt": [
                        "$top_contributor_data.username",
                        0
                    ]
                }
            }
        },

        # Compute completion percentage
        {
            "$addFields": {

                "completion_pct": {
                    "$round": [
                        {
                            "$cond": [
                                {
                                    "$eq": [
                                        "$total_tasks",
                                        0
                                    ]
                                },
                                0,
                                {
                                    "$multiply": [
                                        {
                                            "$divide": [
                                                "$completed",
                                                "$total_tasks"
                                            ]
                                        },
                                        100
                                    ]
                                }
                            ]
                        },
                        1
                    ]
                }
            }
        },

        # Sort highest completion first
        {
            "$sort": {
                "completion_pct": -1
            }
        }
    ]

    result = list(sprints_collection.aggregate(pipeline))

    return result
from db import tasks_collection


def developer_productivity_report():

    pipeline = [

        # Join users with assigned tasks
        {
            "$lookup": {
                "from": "users",
                "localField": "assignee_id",
                "foreignField": "_id",
                "as": "assignee"
            }
        },

        {
            "$unwind": "$assignee"
        },

        # Join activity logs
        {
            "$lookup": {
                "from": "activity_log",
                "localField": "_id",
                "foreignField": "task_id",
                "as": "activity_logs"
            }
        },

        # Extract created log
        {
            "$addFields": {

                "created_log": {
                    "$arrayElemAt": [
                        {
                            "$filter": {
                                "input": "$activity_logs",
                                "as": "log",
                                "cond": {
                                    "$eq": [
                                        "$$log.action",
                                        "created"
                                    ]
                                }
                            }
                        },
                        0
                    ]
                },

                "done_log": {
                    "$arrayElemAt": [
                        {
                            "$filter": {
                                "input": "$activity_logs",
                                "as": "log",
                                "cond": {
                                    "$and": [
                                        {
                                            "$eq": [
                                                "$$log.action",
                                                "status_changed"
                                            ]
                                        },
                                        {
                                            "$eq": [
                                                "$$log.new_value",
                                                "done"
                                            ]
                                        }
                                    ]
                                }
                            }
                        },
                        0
                    ]
                }
            }
        },

        # Compute completion time in hours
        {
            "$addFields": {

                "completion_time_hours": {
                    "$cond": [
                        {
                            "$and": [
                                {"$ne": ["$created_log", None]},
                                {"$ne": ["$done_log", None]}
                            ]
                        },

                        {
                            "$divide": [
                                {
                                    "$subtract": [
                                        "$done_log.timestamp",
                                        "$created_log.timestamp"
                                    ]
                                },
                                1000 * 60 * 60
                            ]
                        },

                        None
                    ]
                }
            }
        },

        # Group per developer
        {
            "$group": {

                "_id": "$assignee.username",

                "tasks_assigned": {
                    "$sum": 1
                },

                "tasks_completed": {
                    "$sum": {
                        "$cond": [
                            {
                                "$eq": [
                                    "$status",
                                    "done"
                                ]
                            },
                            1,
                            0
                        ]
                    }
                },

                "tasks_blocked": {
                    "$sum": {
                        "$cond": [
                            {
                                "$eq": [
                                    "$status",
                                    "blocked"
                                ]
                            },
                            1,
                            0
                        ]
                    }
                },

                "avg_time_todo_to_done": {
                    "$avg": "$completion_time_hours"
                },

                "avg_priority_completed": {
                    "$avg": {
                        "$cond": [
                            {
                                "$eq": [
                                    "$status",
                                    "done"
                                ]
                            },
                            "$priority",
                            None
                        ]
                    }
                }
            }
        },

        # Productivity score
        {
            "$addFields": {

                "productivity_score": {
                    "$multiply": [
                        "$tasks_completed",
                        {
                            "$ifNull": [
                                "$avg_priority_completed",
                                0
                            ]
                        }
                    ]
                }
            }
        },

        # Final output
        {
            "$project": {

                "_id": 0,

                "username": "$_id",

                "tasks_assigned": 1,
                "tasks_completed": 1,
                "tasks_blocked": 1,

                "avg_time_todo_to_done": {
                    "$round": [
                        "$avg_time_todo_to_done",
                        2
                    ]
                },

                "productivity_score": {
                    "$round": [
                        "$productivity_score",
                        2
                    ]
                }
            }
        },

        # Sort highest productivity first
        {
            "$sort": {
                "productivity_score": -1
            }
        }
    ]

    result = list(tasks_collection.aggregate(pipeline))

    return result
from datetime import datetime, timedelta


def sprint_analytics_facet():
    cache_key = "sprint_analytics_facet"
    three_days_ago = datetime.utcnow() - timedelta(days=3)

    pipeline = [

        {
            "$facet": {

                # -------------------------
                # FACET 1: TAG COUNTS
                # -------------------------

                "tag_counts": [

                    {
                        "$unwind": "$tags"
                    },

                    {
                        "$group": {

                            "_id": "$tags",

                            "total_tasks": {
                                "$sum": 1
                            },

                            "done_count": {
                                "$sum": {
                                    "$cond": [
                                        {
                                            "$eq": [
                                                "$status",
                                                "done"
                                            ]
                                        },
                                        1,
                                        0
                                    ]
                                }
                            },

                            "blocked_count": {
                                "$sum": {
                                    "$cond": [
                                        {
                                            "$eq": [
                                                "$status",
                                                "blocked"
                                            ]
                                        },
                                        1,
                                        0
                                    ]
                                }
                            }
                        }
                    },

                    {
                        "$project": {

                            "_id": 0,

                            "tag": "$_id",

                            "total_tasks": 1,
                            "done_count": 1,
                            "blocked_count": 1
                        }
                    }
                ],

                # -------------------------
                # FACET 2: PRIORITY BUCKETS
                # -------------------------

                "priority_buckets": [

                    {
                        "$bucket": {

                            "groupBy": "$priority",

                            "boundaries": [1, 3, 4, 6],

                            "default": "other",

                            "output": {

                                "count": {
                                    "$sum": 1
                                },

                                "completed_tasks": {
                                    "$sum": {
                                        "$cond": [
                                            {
                                                "$eq": [
                                                    "$status",
                                                    "done"
                                                ]
                                            },
                                            1,
                                            0
                                        ]
                                    }
                                }
                            }
                        }
                    },

                    {
                        "$addFields": {

                            "completion_rate": {
                                "$cond": [
                                    {
                                        "$eq": [
                                            "$count",
                                            0
                                        ]
                                    },
                                    0,
                                    {
                                        "$multiply": [
                                            {
                                                "$divide": [
                                                    "$completed_tasks",
                                                    "$count"
                                                ]
                                            },
                                            100
                                        ]
                                    }
                                ]
                            }
                        }
                    }
                ],

                # -------------------------
                # FACET 3: STALE TASKS
                # -------------------------

                "stale_tasks": [

                    {
                        "$match": {

                            "status": {
                                "$in": [
                                    "todo",
                                    "in_progress"
                                ]
                            },

                            "updated_at": {
                                "$lt": three_days_ago
                            }
                        }
                    },

                    {
                        "$lookup": {
                            "from": "users",
                            "localField": "assignee_id",
                            "foreignField": "_id",
                            "as": "assignee"
                        }
                    },

                    {
                        "$unwind": "$assignee"
                    },

                    {
                        "$project": {

                            "_id": 0,

                            "task_title": "$title",

                            "assignee": "$assignee.username",

                            "status": 1,

                            "days_stale": {
                                "$round": [
                                    {
                                        "$divide": [
                                            {
                                                "$subtract": [
                                                    datetime.utcnow(),
                                                    "$updated_at"
                                                ]
                                            },
                                            1000 * 60 * 60 * 24
                                        ]
                                    },
                                    1
                                ]
                            }
                        }
                    }
                ]
            }
        }
    ]

    result = list(tasks_collection.aggregate(pipeline))

    set_cache(cache_key, result)

    return result