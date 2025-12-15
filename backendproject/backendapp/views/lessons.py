from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q

from backendapp.auth.custom_jwt_auth import CustomJWTAuthentication
from backendapp.models.models import Lesson, Subject, Teacher, Student, Parent
from backendapp.models.enums import RoleEnum
from backendapp.serializers.lessons_serializer import LessonSerializer


class LessonPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 100


class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    pagination_class = LessonPagination
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        user = request.user
        role = user.role.lower()
        subject_id = request.query_params.get('subject_id')

        if not subject_id:
            return Response({"detail": "The 'subject_id' query parameter is required."},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            subject = Subject.objects.get(id=subject_id)
        except Subject.DoesNotExist:
            return Response({"detail": "Subject not found."}, status=status.HTTP_404_NOT_FOUND)

        if role == "admin":
            lessons = Lesson.objects.filter(subject=subject)

        elif role == "teacher":
            try:
                teacher = Teacher.objects.get(user=user)
                if subject.teacher != teacher:
                    return Response({"detail": "Unauthorized access to this subject."},
                                    status=status.HTTP_403_FORBIDDEN)
                lessons = Lesson.objects.filter(subject=subject)
            except Teacher.DoesNotExist:
                return Response({"detail": "Teacher not found."}, status=status.HTTP_404_NOT_FOUND)

        elif role == "student":
            try:
                student = Student.objects.get(user=user)
                if subject.classroom != student.classroom:
                    return Response({"detail": "This subject does not belong to your class."},
                                    status=status.HTTP_403_FORBIDDEN)
                lessons = Lesson.objects.filter(subject=subject)
            except Student.DoesNotExist:
                return Response({"detail": "Student not found."}, status=status.HTTP_404_NOT_FOUND)

        elif role == "parent":
            try:
                parent = Parent.objects.get(user=user)
                classrooms = [child.classroom for child in parent.children.all()]
                if subject.classroom not in classrooms:
                    return Response({"detail": "None of your children belong to this class."},
                                    status=status.HTTP_403_FORBIDDEN)
                lessons = Lesson.objects.filter(subject=subject)
            except Parent.DoesNotExist:
                return Response({"detail": "Parent not found."}, status=status.HTTP_404_NOT_FOUND)

        else:
            return Response({"detail": f"Invalid role: {role}"}, status=status.HTTP_400_BAD_REQUEST)

        page = self.paginate_queryset(lessons)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(lessons, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            lesson = serializer.save()
            return Response({
                "message": "Lesson created successfully",
                "lesson": LessonSerializer(lesson).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def retrieve(self, request, *args, **kwargs):
        lesson = self.get_object()
        serializer = self.get_serializer(lesson)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def update(self, request, *args, **kwargs):
        lesson = self.get_object()
        serializer = self.get_serializer(lesson, data=request.data)
        if serializer.is_valid():
            updated_lesson = serializer.save()
            return Response({
                "message": "Lesson updated successfully (PUT)",
                "lesson": LessonSerializer(updated_lesson).data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def partial_update(self, request, *args, **kwargs):
        lesson = self.get_object()
        serializer = self.get_serializer(lesson, data=request.data, partial=True)
        if serializer.is_valid():
            updated_lesson = serializer.save()
            return Response({
                "message": "Lesson partially updated (PATCH)",
                "lesson": LessonSerializer(updated_lesson).data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, *args, **kwargs):
        lesson = self.get_object()
        lesson.delete()
        return Response({"message": "Lesson deleted successfully."}, status=status.HTTP_204_NO_CONTENT)

