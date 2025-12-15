from rest_framework import serializers
from backendapp.models.models import Lesson

class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ['id', 'title', 'grade', 'color', 'icon', 'objective',
                   'topics', 'videos', 'assignments', 'date', 'statua']
  
      




