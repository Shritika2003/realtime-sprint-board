import json

from bson import ObjectId
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .db import tasks_collection
from .signals import update_task_status


@csrf_exempt
def update_task_api(request, task_id):

    if request.method != "PATCH":

        return JsonResponse({
            "error": "Only PATCH method allowed"
        }, status=405)

    try:

        body = json.loads(request.body)

        new_status = body.get("status")
        updated_by = body.get("updated_by")

        if not new_status or not updated_by:

            return JsonResponse({
                "error": "status and updated_by required"
            }, status=400)

        # Update task using signal architecture
        result = update_task_status(
            task_id=task_id,
            new_status=new_status,
            updated_by=updated_by
        )

        # Fetch updated task
        updated_task = tasks_collection.find_one({
            "_id": ObjectId(task_id)
        })

        # Broadcast realtime update
        channel_layer = get_channel_layer()

        sprint_group = f"sprint_{updated_task['sprint_id']}"

        async_to_sync(channel_layer.group_send)(
            sprint_group,
            {
                "type": "task_updated_event",

                "data": {
                    "task_id": str(updated_task["_id"]),
                    "title": updated_task["title"],
                    "status": updated_task["status"],
                    "priority": updated_task["priority"]
                }
            }
        )

        return JsonResponse({
            "message": "Task updated and broadcasted",
            "result": result
        })

    except Exception as e:

        return JsonResponse({
            "error": str(e)
        }, status=500)