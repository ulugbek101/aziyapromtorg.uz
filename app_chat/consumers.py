from channels.generic.websocket import AsyncWebsocketConsumer
from .models import ChatSession, ChatMessage
import json
from asgiref.sync import sync_to_async
from django.utils.translation import gettext_lazy as _


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Get fullname and IP from the query parameters or scope
        self.ip = self.scope.get('url_route').get('kwargs').get('room_name').split("_")[1] or self.scope['client'][0]  # Client IP address

        # Retrieve or create a ChatSession based on ip and fullname
        self.chat_session = await sync_to_async(self.get_or_create_chat_session)()
        self.prev_chat_messages = await sync_to_async(self.get_prev_chat_messages)()

        # Generate room name based on session details
        self.room_name = f"chat_{self.chat_session.ip}_{self.chat_session.fullname}"
        self.room_group_name = self.room_name

        # Add the user to the group (chat room)
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

        await self.send(text_data=json.dumps({
            'connection': {
                'status': 200,
                'message': 'Connected',
            },
            'messages': self.prev_chat_messages,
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
        full_name = text_data_json['fullName']
        ip = text_data_json['ip']

        # Save the received message to the database
        chat_message = await sync_to_async(self.create_chat_message)(message=message, sender=full_name)

        # Broadcast the message to the group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'ip': chat_message.session.ip,
                'message': chat_message.content,
                'sender': chat_message.sender,
                'created': chat_message.created.strftime('%Y-%m-%d %H:%M:%S')
            }
        )

    async def chat_message(self, event):
        # Send the message to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'chat_message',
            'ip': event['ip'],
            'message': event['message'],
            'sender': event['sender'],
            'created': event['created']
        }))

    def get_or_create_chat_session(self):
        chat_session, created = ChatSession.objects.get_or_create(ip=self.ip)
        return chat_session

    def get_prev_chat_messages(self):
        messages = ChatMessage.objects.filter(session=self.chat_session).order_by('created')
        return [
            {
                'ip': msg.session.ip,
                'sender': msg.sender,
                'content': msg.content,
                'created': msg.created.strftime('%Y-%m-%d %H:%M:%S')
            }
            for msg in messages
        ]

    def create_chat_message(self, message, sender):
        chat_message = ChatMessage.objects.create(
            session=self.chat_session,
            sender=sender,
            content=message
        )

        return chat_message