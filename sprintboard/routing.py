from django.urls import re_path
from .consumers import SprintConsumer

websocket_urlpatterns = [
    re_path(r'ws/sprint/(?P<sprint_id>\w+)/$', SprintConsumer.as_asgi()),
]