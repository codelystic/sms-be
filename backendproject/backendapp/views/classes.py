from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q

from backendapp.auth.custom_jwt_auth import CustomJWTAuthentication
from backendapp.models.models import Classroom, Teacher, Student, Parent
from backendapp.serializers.classes_serializer import ClassSerializer, SingleClassSerializer


class ClassroomPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 100


class ClassroomViewSet(viewsets.ModelViewSet):
    queryset = Classroom.objects.all()
    serializer_class = ClassSerializer
    pagination_class = ClassroomPagination
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated]

    # GET
    def list(self, request, *args, **kwargs):
        user = request.user
        role = user.role.lower()
        search_query = request.query_params.get("search")

        if role == "admin":
            classrooms = Classroom.objects.all()

        elif role == "teacher":
            try:
                teacher = Teacher.objects.get(user=user)
                classrooms = teacher.classrooms.all()
            except Teacher.DoesNotExist:
                return Response({"detail": "Teacher data not found."}, status=status.HTTP_404_NOT_FOUND)

        elif role == "student":
            try:
                student = Student.objects.get(user=user)
                if student.classroom:
                    classrooms = [student.classroom]
                else:
                    return Response({"detail": "Student is not enrolled in any class."}, status=status.HTTP_404_NOT_FOUND)
            except Student.DoesNotExist:
                return Response({"detail": "Student data not found."}, status=status.HTTP_404_NOT_FOUND)

        elif role == "parent":
            try:
                parent = Parent.objects.get(user=user)
                children = parent.students.all()
                classrooms = list({child.classroom for child in children if child.classroom})
                if not classrooms:
                    return Response({"detail": "Parent has no children enrolled in any class."}, status=status.HTTP_404_NOT_FOUND)
            except Parent.DoesNotExist:
                return Response({"detail": "Parent data not found."}, status=status.HTTP_404_NOT_FOUND)

        else:
            return Response({"detail": f"Invalid role: '{role}'."}, status=status.HTTP_400_BAD_REQUEST)

        if search_query:
            classrooms = [c for c in classrooms if search_query.lower() in c.name.lower()]

        page = self.paginate_queryset(classrooms)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(classrooms, many=True)
        return Response(serializer.data)

    # POST
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            classroom = serializer.save()
            return Response({
                "message": "Classroom created successfully",
                "classroom": self.get_serializer(classroom).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # GET (Detail)
    def retrieve(self, request, *args, **kwargs):
        classroom = self.get_object()
        serializer = SingleClassSerializer(classroom)
        return Response(serializer.data)

    # PUT
    def update(self, request, *args, **kwargs):
        classroom = self.get_object()
        serializer = self.get_serializer(classroom, data=request.data)
        if serializer.is_valid():
            updated_class = serializer.save()
            return Response({
                "message": "Classroom updated successfully (PUT)",
                "classroom": self.get_serializer(updated_class).data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # PATCH
    def partial_update(self, request, *args, **kwargs):
        classroom = self.get_object()
        serializer = self.get_serializer(classroom, data=request.data, partial=True)
        if serializer.is_valid():
            updated_class = serializer.save()
            return Response({
                "message": "Classroom partially updated (PATCH)",
                "classroom": self.get_serializer(updated_class).data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # DELETE
    def destroy(self, request, *args, **kwargs):
        classroom = self.get_object()
        classroom.delete()
        return Response({"message": "Classroom deleted successfully."}, status=status.HTTP_204_NO_CONTENT)
