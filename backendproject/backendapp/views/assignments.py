from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from backendapp.auth.custom_jwt_auth import CustomJWTAuthentication
from django.contrib.auth.models import User
from backendapp.serializers.assignments_serializer import AssignmentSerializer
from backendapp.models.models import Assignment, Teacher, Student, Parent, Subject, Lesson


class AssignmentViewSet(viewsets.ModelViewSet):
    queryset = Assignment.objects.all()
    serializer_class = AssignmentSerializer
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        user = request.user
        subject_id = request.query_params.get('subject_id')
        lesson_id = request.query_params.get('lesson_id')

        print(f"🔎 Authenticated user: {user.username}, Subject ID: {subject_id}, Lesson ID: {lesson_id}")

        if not subject_id or not lesson_id:
            return Response(
                {"detail": "'subject_id' and 'lesson_id' query parameters are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            subject = Subject.objects.get(id=subject_id)
        except Subject.DoesNotExist:
            return Response({"detail": "Subject not found."}, status=status.HTTP_404_NOT_FOUND)

        try:
            lesson = Lesson.objects.get(id=lesson_id)
            if lesson.subject_id != subject.id:
                return Response({"detail": "Lesson does not belong to the specified subject."}, status=status.HTTP_400_BAD_REQUEST)
        except Lesson.DoesNotExist:
            return Response({"detail": "Lesson not found."}, status=status.HTTP_404_NOT_FOUND)

        role = user.role.lower()
        print(f"👤 Role: {role}")

        try:
            if role == "admin":
                assignments = Assignment.objects.filter(subject=subject, lesson=lesson)

            elif role == "teacher":
                teacher = Teacher.objects.get(user=user)
                if subject.teacher != teacher:
                    return Response({"detail": "Unauthorized access to this subject."}, status=status.HTTP_403_FORBIDDEN)
                assignments = Assignment.objects.filter(subject=subject, lesson=lesson)

            elif role == "student":
                student = Student.objects.get(user=user)
                if student.classroom != subject.classroom:
                    return Response({"detail": "This subject does not belong to your class."}, status=status.HTTP_403_FORBIDDEN)
                assignments = Assignment.objects.filter(subject=subject, lesson=lesson)

            elif role == "parent":
                parent = Parent.objects.get(user=user)
                classrooms = [child.classroom for child in parent.students.all()]
                if subject.classroom not in classrooms:
                    return Response({"detail": "None of your children belong to this class."}, status=status.HTTP_403_FORBIDDEN)
                assignments = Assignment.objects.filter(subject=subject, lesson=lesson)

            else:
                return Response({"detail": f"Invalid role: {role}"}, status=status.HTTP_400_BAD_REQUEST)

        except (Teacher.DoesNotExist, Student.DoesNotExist, Parent.DoesNotExist):
            return Response({"detail": f"{role.capitalize()} record not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = self.get_serializer(assignments, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def create(self, request, *args, **kwargs):
        print("📥 Creating a new assignment.")
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            assignment = serializer.save()
            print(f"✅ Assignment created: {assignment}")
            return Response(
                {
                    "message": "Assignment created successfully",
                    "assignment": AssignmentSerializer(assignment).data
                },
                status=status.HTTP_201_CREATED
            )
        print(f"❌ Creation failed: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
