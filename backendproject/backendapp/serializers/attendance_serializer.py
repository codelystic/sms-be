from rest_framework import serializers
from backendapp.models.models import Attendance

class AttendanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = ['name', 'grade', 'date', 'status', 'avatar']

  