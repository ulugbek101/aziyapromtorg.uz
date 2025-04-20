from channels.generic.websocket import AsyncWebsocketConsumer
from .models import ChatSession
import json
from asgiref.sync import sync_to_async
from django.utils.translation import gettext_lazy as _


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Get fullname and IP from the query parameters or scope
        self.ip = self.scope['client'][0]  # Client IP address

        # Retrieve or create a ChatSession based on ip and fullname
        self.chat_session = await sync_to_async(self.get_or_create_chat_session)()

        # Generate room name based on session details
        self.room_name = f"chat_{self.chat_session.ip}_{self.chat_session.fullname}"
        self.room_group_name = self.room_name

        # Add the user to the group (chat room)
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

        welcome_message = _("Здравствуйте, чем могу помочь ?")
        await self.send(text_data=json.dumps({
            'connection': {
                'status': 200,
                'message': 'Connected',
            },
            'message': welcome_message
        }))

    async def disconnect(self, close_code):
        # Leave the group when the WebSocket disconnects
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        # Handle the received message
        text_data_json = json.loads(text_data)
        message = text_data_json['message']

        # Save the received message to the database
        chat_message = ChatMessage.objects.create(
            session=self.chat_session,
            sender=self.chat_session.fullname,
            content=message
        )

        # Broadcast the message to the group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'sender': self.chat_session.fullname,
                'created': chat_message.created.strftime('%Y-%m-%d %H:%M:%S')
            }
        )

    async def chat_message(self, event):
        # Send the message to WebSocket
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'sender': event['sender'],
            'created': event['created']
        }))

    def get_or_create_chat_session(self):
        chat_session, created = ChatSession.objects.get_or_create(ip=self.ip)
        return chat_session
