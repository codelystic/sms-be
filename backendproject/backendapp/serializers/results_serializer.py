from rest_framework import serializers
from backendapp.models.models import Result

class ResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = Result
        fields = ['id', 'subject', 'className', 'year', 'examType', 'term', 'date','score','total', 'grade', 'remarks', 'color' ]

