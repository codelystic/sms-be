from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from django.contrib.auth.hashers import make_password

from backendapp.auth.custom_jwt_auth import CustomJWTAuthentication
from backendapp.models.models import User, Teacher, Student, Parent
from backendapp.models.enums import RoleEnum
from backendapp.serializers.teachers_serializer import TeacherSerializer


class TeacherPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 100


class TeacherViewSet(viewsets.ModelViewSet):
    queryset = Teacher.objects.all()
    serializer_class = TeacherSerializer
    pagination_class = TeacherPagination
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated]
# Get
    def list(self, request, *args, **kwargs):
        user = request.user
        role = user.role.lower()
        search_query = request.query_params.get("search")

        if role == "admin":
            teachers = Teacher.objects.all()
        elif role == "teacher":
            try:
                teacher = Teacher.objects.get(user=user)
                teachers = Teacher.objects.filter(id=teacher.id)
            except Teacher.DoesNotExist:
                return Response({"detail": "Teacher data not found."}, status=status.HTTP_404_NOT_FOUND)
        elif role == "student":
            try:
                student = Student.objects.get(user=user)
                teachers = Teacher.objects.filter(students=student)
            except Student.DoesNotExist:
                return Response({"detail": "Student data not found."}, status=status.HTTP_404_NOT_FOUND)
        elif role == "parent":
            try:
                parent = Parent.objects.get(user=user)
                children = parent.children.all()
                teachers = Teacher.objects.filter(students__in=children).distinct()
            except Parent.DoesNotExist:
                return Response({"detail": "Parent data not found."}, status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({"detail": f"Invalid role: '{role}'."}, status=status.HTTP_400_BAD_REQUEST)

        if search_query:
            teachers = teachers.filter(
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query) |
                Q(email__icontains=search_query)
            )

        page = self.paginate_queryset(teachers)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(teachers, many=True)
        return Response(serializer.data)
# Post
    def create(self, request, *args, **kwargs):
        data = request.data
        print("Incoming Data:", data)

        username = data.get("username")
        password = data.get("password")
        first_name = data.get("first_name")
        last_name = data.get("last_name")
        dob = data.get("dob")
        email = data.get("email")
        phone = data.get("phone")

        # Validation
        missing_fields = []
        for field in ["username", "password", "first_name", "last_name", "dob", "email"]:
            if not data.get(field):
                missing_fields.append(field)

        if missing_fields:
            return Response(
                {"error": f"Missing required fields: {', '.join(missing_fields)}"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Create user
            user = User.objects.create(
                username=username,
                password=make_password(password),
                role=RoleEnum.TEACHER.value
            )

            # Create teacher profile
            teacher = Teacher.objects.create(
                user=user,
                first_name=first_name,
                last_name=last_name,
                date_of_birth=dob,
                email=email,
                phone_number=phone
            )

            serializer = self.get_serializer(teacher)
            return Response({
                "message": "Teacher created successfully",
                "teacher": serializer.data
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            print("Create error:", e)
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
# Get
    def retrieve(self, request, *args, **kwargs):
        teacher = self.get_object()
        serializer = self.get_serializer(teacher)
        return Response(serializer.data)

    def update(self, request, *args, **kwargs):
        teacher = self.get_object()
        serializer = self.get_serializer(teacher, data=request.data)
        if serializer.is_valid():
            teacher = serializer.save()
            return Response({
                "message": "Teacher updated successfully (PUT)",
                "teacher": serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def partial_update(self, request, *args, **kwargs):
        teacher = self.get_object()
        serializer = self.get_serializer(teacher, data=request.data, partial=True)
        if serializer.is_valid():
            teacher = serializer.save()
            return Response({
                "message": "Teacher partially updated (PATCH)",
                "teacher": serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, *args, **kwargs):
        teacher = self.get_object()
        teacher.delete()
        return Response({"message": "Teacher deleted successfully."}, status=status.HTTP_204_NO_CONTENT)
