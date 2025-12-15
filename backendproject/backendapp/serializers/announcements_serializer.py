from rest_framework import serializers
from backendapp.models.models import Announcement

class AnnouncementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Announcement
        fields = ['id', 'itle', 'date', 'description', 'author', 'category', 'pinned', 'views', 'comments']



  