import json
from asgiref.sync import sync_to_async
from ipaddress import ip_address

from .models import ChatSession, ChatMessage

from django.utils import timezone
from channels.generic.websocket import AsyncWebsocketConsumer


class ChatConsumer(AsyncWebsocketConsumer):
    active_rooms = {
        'admin': []
    }

    async def connect(self):
        self.is_admin = self.scope['user'].is_authenticated and self.scope['user'].is_staff
        self.ip = self.scope.get('url_route').get('kwargs').get('room_name').split("_")[-1] or self.scope['client'][0]

        # Get or create the user's chat session
        self.chat_session = await sync_to_async(self.get_or_create_chat_session)()
        self.prev_chat_messages = await sync_to_async(self.get_prev_chat_messages)()

        # Create the user's room name
        self.room_name = f"chat_{self.chat_session.ip}"
        self.room_group_name = self.room_name

        if self.room_name not in ChatConsumer.active_rooms:
            ChatConsumer.active_rooms[self.room_name] = []

        ChatConsumer.active_rooms[self.room_name].append(self.channel_name)

        # Update user's last online time
        await sync_to_async(self.update_last_online_time)(self.ip)

        # Add the user to their own group (chat room)
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)

        # Accept the WebSocket connection
        await self.accept()

        if not self.is_admin:
            # Send previous chat messages
            await self.send(text_data=json.dumps({
                'type': 'initialConnection',
                'connection': {'status': 200, 'message': 'Connected'},
                'messages': self.prev_chat_messages,
                'admin_status': 'online' if len(self.active_rooms['admin']) > 0 else 'offline',
            }))
        elif self.is_admin:

            all_messages = {}
            all_chat_sessions = await sync_to_async(self.get_all_chat_sessions)()

            for session in all_chat_sessions:
                user_messages = await sync_to_async(self.get_user_messages)(session['ip'])
                all_messages[session['ip']] = {
                    'ip': session['ip'],
                    'fullname': session['fullname'],
                    'last_online': session['last_online'],
                    'messages': user_messages,
                }

            await self.send(text_data=json.dumps({
                'type': 'initialConnection',
                'connection': {'status': 200, 'message': 'Connected'},
                'messages': all_messages,
            }))

        if self.is_admin:
            # Add admin to admins room
            await self.channel_layer.group_add('admin', self.channel_name)
            ChatConsumer.active_rooms['admin'].append(self.channel_name)

            # Notify all users about admin's online status
            await self.notify_admin_status("online")

    async def disconnect(self, close_code):
        ChatConsumer.active_rooms[self.room_name].remove(self.channel_name)

        if not ChatConsumer.active_rooms[self.room_name]:  # If no users are left in the room
            del ChatConsumer.active_rooms[self.room_name]

        # Remove user from both their own group and the admin group
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

        if self.is_admin:
            # Remove admin from admins room
            await self.channel_layer.group_discard('admin', self.channel_name)
            ChatConsumer.active_rooms['admin'].remove(self.channel_name)

            # Notify all users about admin's offline status
            await self.notify_admin_status("offline")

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

        if not self.is_admin:
            await self.channel_layer.group_send(
                'admin',
                {
                    'type': 'chat_message',
                    'ip': chat_message.session.ip,
                    'message': chat_message.content,
                    'sender': chat_message.sender,
                    'created': chat_message.created.strftime('%Y-%m-%d %H:%M:%S')
                }
            )
        else:
            await self.channel_layer.group_send(
                f'chat_{ip}',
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

    @staticmethod
    def get_all_chat_sessions():
        return [
            {
                'ip': f'{session.ip}',
                'fullname': session.fullname,
                'last_online': session.last_online.strftime('%Y-%m-%d %H:%M:%S')
            }
            for session in ChatSession.objects.all()
        ]

    @staticmethod
    def get_user_messages(session: str):
        return [
            {
                'message': user_message.content,
                'created': user_message.created.strftime('%Y-%m-%d %H:%M:%S')
            }
            for user_message in ChatMessage.objects.filter(session=ip_address(session))
        ]

    def create_chat_message(self, message, sender):
        chat_message = ChatMessage.objects.create(
            session=self.chat_session,
            sender=sender,
            content=message
        )

        return chat_message

    @staticmethod
    def update_last_online_time(ip: str):
        try:
            session = ChatSession.objects.get(ip=ip)
            session.last_online = timezone.now()
            session.save()
        except Exception as e:
            print("Cannot update last online", e)

    async def notify_admin_status(self, status):
        for user_room in ChatConsumer.active_rooms:
            await self.channel_layer.group_send(
                user_room,
                {
                    "type": "admin_status",
                    "status": status
                }
            )

    async def admin_status(self, event):
        # This method handles the admin status being broadcasted
        status = event['status']

        # Send the admin status to the client
        await self.send(text_data=json.dumps({
            'type': 'admin_status',
            'status': status,
        }))
