from rest_framework import serializers
from backendapp.models.models import Assignment

class AssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assignment
        fields = ['id', 'title', 'description', 'dueDate',  'class','status', 'assignedDate', 'teacher' ] 
   