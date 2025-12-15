from rest_framework import serializers
from backendapp.models.models import Exam

class ExamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exam
        fields = ['id', 'subject','className', 'year','type','date', 'time', 'duration', 'location','color']






