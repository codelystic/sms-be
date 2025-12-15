from rest_framework import serializers
from backendapp.models.models import Classroom
from backendapp.models.models import Lesson, Event
class ClassSerializer(serializers.ModelSerializer):
    # class_teacher = (
    #     serializers.StringRelatedField()
    # )  # Add this to handle the foreign key

    class Meta:
        model = Classroom
        fields = "__all__"  # Assuming you want all fields from Classroom


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ['title', 'date', 'subject']

class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ['name', 'date', 'type']


class SingleClassSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True)
    events = EventSerializer(many=True, read_only=True)
    students = serializers.SerializerMethodField()
    subjects = serializers.SerializerMethodField()
    teacher = serializers.CharField(source='class_teacher.name', read_only=True)
    email = serializers.EmailField(source='class_teacher.email', read_only=True)

    class Meta:
        model = Classroom
        fields = [
            'id', 'class_name', 'section', 'description', 'schedule', 'room',
            'teacher', 'email', 'students', 'subjects', 'lessons', 'events', 'materials'
        ]

    def get_students(self, obj):
        return obj.students.count() if hasattr(obj, 'students') else 0

    def get_subjects(self, obj):
        return obj.subjects.count() if hasattr(obj, 'subjects') else 0
