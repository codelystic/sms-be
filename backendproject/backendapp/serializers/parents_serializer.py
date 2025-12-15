from rest_framework import serializers
from backendapp.models.models import Parent

class ParentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Parent
        fields = [
            "id",
            "parent_code",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "students",
        ]
