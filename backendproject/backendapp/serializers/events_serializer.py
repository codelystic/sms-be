from rest_framework import serializers
from backendapp.models.models import Event

class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields =  ['id', 'event_name', 'event_date', 'event_time', 'event_location', 'created_at', 'updated_at']