from rest_framework import serializers
from backendapp.models.models import Teacher, Classroom, Subject


class ClassroomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Classroom
        fields = "__all__"  # Assuming you want all fields from Classroom


class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = "__all__"  # Assuming you want all fields from Subject


class TeacherSerializer(serializers.ModelSerializer):
    assigned_class = ClassroomSerializer(read_only=True)
    assigned_subjects = SubjectSerializer(read_only=True, many=True)

    # Optional write support (send only IDs on POST/PUT)
    assigned_class_id = serializers.PrimaryKeyRelatedField(
        source="assigned_class", queryset=Classroom.objects.all(), write_only=True
    )
    assigned_subject_ids = serializers.PrimaryKeyRelatedField(
        source="assigned_subjects",
        queryset=Subject.objects.all(),
        many=True,
        write_only=True,
    )

    class Meta:
        model = Teacher
        fields = [
            "id",
            "first_name",
            "last_name",
            "teacher_code",
            "CNIC",
            "phone_number",
            "email",
            "joining_date",
            "date_of_birth",
            "experience_years",
            "qualification",
            "salary",
            "address",
            "description",
            "assigned_class",
            "assigned_class_id",
            "assigned_subjects",
            "assigned_subject_ids",
        ]
