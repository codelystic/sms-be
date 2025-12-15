from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q

from backendapp.auth.custom_jwt_auth import CustomJWTAuthentication
from backendapp.models.models import Exam, Teacher, Student, Parent, Subject, Classroom
from backendapp.serializers.exams_serializer import ExamSerializer


class ExamViewSet(viewsets.ModelViewSet):
    queryset = Exam.objects.all()
    serializer_class = ExamSerializer
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated]

    # GET /exams/
    def list(self, request, *args, **kwargs):
        user = request.user
        role = user.role.lower()
        classroom_id = request.query_params.get("classroom_id")
        subject_id = request.query_params.get("subject_id")

        if not classroom_id or not subject_id:
            return Response(
                {"detail": "'classroom_id' and 'subject_id' query parameters are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            classroom = Classroom.objects.get(id=classroom_id)
        except Classroom.DoesNotExist:
            return Response({"detail": "Classroom not found."}, status=status.HTTP_404_NOT_FOUND)

        try:
            subject = Subject.objects.get(id=subject_id)
        except Subject.DoesNotExist:
            return Response({"detail": "Subject not found."}, status=status.HTTP_404_NOT_FOUND)

        try:
            if role == "admin":
                exams = Exam.objects.filter(classroom=classroom, subject=subject)

            elif role == "teacher":
                teacher = Teacher.objects.get(user=user)
                if subject.teacher != teacher:
                    return Response({"detail": "Unauthorized access to this subject."}, status=status.HTTP_403_FORBIDDEN)
                exams = Exam.objects.filter(classroom=classroom, subject=subject)

            elif role == "student":
                student = Student.objects.get(user=user)
                if student.classroom != classroom:
                    return Response({"detail": "This classroom does not belong to you."}, status=status.HTTP_403_FORBIDDEN)
                exams = Exam.objects.filter(classroom=classroom, subject=subject)

            elif role == "parent":
                parent = Parent.objects.get(user=user)
                children = parent.children.all()
                if not children.filter(classroom=classroom).exists():
                    return Response({"detail": "None of your children belong to this class."}, status=status.HTTP_403_FORBIDDEN)
                exams = Exam.objects.filter(classroom=classroom, subject=subject)

            else:
                return Response({"detail": f"Invalid role: '{role}'."}, status=status.HTTP_400_BAD_REQUEST)

        except (Teacher.DoesNotExist, Student.DoesNotExist, Parent.DoesNotExist):
            return Response({"detail": f"{role.capitalize()} record not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = self.get_serializer(exams, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # POST /exams/
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            exam = serializer.save()
            return Response({
                "message": "Exam created successfully",
                "exam": ExamSerializer(exam).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # GET /exams/<id>/
    def retrieve(self, request, *args, **kwargs):
        exam = self.get_object()
        serializer = self.get_serializer(exam)
        return Response(serializer.data)

    # PUT /exams/<id>/
    def update(self, request, *args, **kwargs):
        exam = self.get_object()
        serializer = self.get_serializer(exam, data=request.data)
        if serializer.is_valid():
            exam = serializer.save()
            return Response({
                "message": "Exam updated successfully (PUT)",
                "exam": serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # PATCH /exams/<id>/
    def partial_update(self, request, *args, **kwargs):
        exam = self.get_object()
        serializer = self.get_serializer(exam, data=request.data, partial=True)
        if serializer.is_valid():
            exam = serializer.save()
            return Response({
                "message": "Exam partially updated (PATCH)",
                "exam": serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # DELETE /exams/<id>/
    def destroy(self, request, *args, **kwargs):
        exam = self.get_object()
        exam.delete()
        return Response({"message": "Exam deleted successfully."}, status=status.HTTP_204_NO_CONTENT)
