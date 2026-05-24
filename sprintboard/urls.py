from django.urls import path

from .views import update_task_api

urlpatterns = [

    path(
        "tasks/<str:task_id>/",
        update_task_api
    ),
]