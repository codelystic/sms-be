from rest_framework import serializers
from backendapp.models.models import Student, Classroom


class ClassroomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Classroom
        fields = ["class_name", "id"]  # Assuming you want all fields from Classroom


class StudentSerializer(serializers.ModelSerializer):
    classroom = ClassroomSerializer(read_only=True)
    classroom_id = serializers.PrimaryKeyRelatedField(
        queryset=Classroom.objects.all(), source="classroom", write_only=True
    )

    class Meta:
        model = Student
        fields = "__all__"  # Assuming you want all fields from Student
