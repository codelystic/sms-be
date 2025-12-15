from rest_framework import serializers
from backendapp.models.models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'password', 'gender', 'role']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        # Capitalize gender and role if they exist
        if representation.get("gender"):
            representation["gender"] = representation["gender"].upper()
        if representation.get("role"):
            representation["role"] = representation["role"].upper()
        return representation















from rest_framework import serializers
# from backendapp.models.models import User

# class UserSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = User
#         fields = ['id', 'username', 'password', 'gender', 'role']
#         extra_kwargs = {
#             'password': {'write_only': True}
#         }
        


