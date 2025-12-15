from rest_framework import serializers
from backendapp.models.models import Subject,  Assignment, Exam, Result, Attendance

class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ['id', 'subject_name', 'subject_code', 'subject_type', 'subject_status']
       

