import json

from channels.generic.websocket import WebsocketConsumer
from asgiref.sync import async_to_sync


class SprintConsumer(WebsocketConsumer):

    def connect(self):

        self.sprint_id = self.scope['url_route']['kwargs']['sprint_id']

        self.group_name = f"sprint_{self.sprint_id}"

        async_to_sync(self.channel_layer.group_add)(
            self.group_name,
            self.channel_name
        )

        self.accept()

        self.send(text_data=json.dumps({
            "message": "WebSocket connected successfully",
            "sprint_id": self.sprint_id,
            "group": self.group_name
        }))

    def disconnect(self, close_code):

        async_to_sync(self.channel_layer.group_discard)(
            self.group_name,
            self.channel_name
        )

    def receive(self, text_data):

        data = json.loads(text_data)

        self.send(text_data=json.dumps({
            "status": "success",
            "received_data": data
        }))

    def task_updated_event(self, event):

        self.send(text_data=json.dumps({

            "event": "task_updated",

            "data": event["data"]
        }))