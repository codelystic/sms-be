from rest_framework import serializers
from backendapp.models.models import Message

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields =  ['id', 'sender', 'receiver', 'subject', 'message_body', 'sent_at', 'read_at']