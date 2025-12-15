from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from django.contrib.auth.hashers import make_password

from backendapp.models.models import Student, User, Teacher, Parent
from backendapp.models.enums import RoleEnum
from backendapp.serializers.students_serializer import StudentSerializer
from backendapp.auth.custom_jwt_auth import CustomJWTAuthentication


class StudentPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 100


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    pagination_class = StudentPagination
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated]

    # GET - List Students
    def list(self, request, *args, **kwargs):
        user = request.user
        role = user.role.lower()
        search_query = request.query_params.get("search")

        if role == "admin":
            students = Student.objects.all()
        elif role == "teacher":
            try:
                teacher = Teacher.objects.get(user=user)
                students = Student.objects.filter(classroom__teachers=teacher)
            except Teacher.DoesNotExist:
                return Response({"detail": "Teacher not found."}, status=status.HTTP_404_NOT_FOUND)
        elif role == "parent":
            try:
                parent = Parent.objects.get(user=user)
                students = parent.students.all()
            except Parent.DoesNotExist:
                return Response({"detail": "Parent not found."}, status=status.HTTP_404_NOT_FOUND)
        elif role == "student":
            try:
                student = Student.objects.get(user=user)
                students = Student.objects.filter(id=student.id)
            except Student.DoesNotExist:
                return Response({"detail": "Student not found."}, status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({"detail": f"Invalid role: '{role}'."}, status=status.HTTP_400_BAD_REQUEST)

        if search_query:
            students = students.filter(
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query) |
                Q(email__icontains=search_query)
            )

        page = self.paginate_queryset(students)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(students, many=True)
        return Response(serializer.data)

    # POST - Create Student
    def create(self, request, *args, **kwargs):
        data = request.data
        print("Incoming Data:", data)

        username = data.get("username")
        password = data.get("password")
        first_name = data.get("first_name")
        last_name = data.get("last_name")
        dob = data.get("date_of_birth")
        email = data.get("email")
        phone = data.get("phone_number")
        address = data.get("address")
        classroom_id = data.get("classroom")

        missing_fields = []
        for field in ["username", "password", "first_name", "last_name", "date_of_birth", "email", "classroom"]:
            if not data.get(field):
                missing_fields.append(field)

        if missing_fields:
            return Response(
                {"error": f"Missing required fields: {', '.join(missing_fields)}"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.create(
                username=username,
                password=make_password(password),
                role=RoleEnum.STUDENT.value
            )

            student = Student.objects.create(
                user=user,
                first_name=first_name,
                last_name=last_name,
                date_of_birth=dob,
                email=email,
                phone_number=phone,
                address=address,
                classroom_id=classroom_id
            )

            serializer = self.get_serializer(student)
            return Response({
                "message": "Student created successfully",
                "student": serializer.data
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            print("Create error:", e)
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    # GET - Retrieve Single Student
    def retrieve(self, request, *args, **kwargs):
        student = self.get_object()
        serializer = self.get_serializer(student)
        return Response(serializer.data)

    # PUT - Full Update
    def update(self, request, *args, **kwargs):
        student = self.get_object()
        serializer = self.get_serializer(student, data=request.data)
        if serializer.is_valid():
            student = serializer.save()
            return Response({
                "message": "Student updated successfully (PUT)",
                "student": serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # PATCH - Partial Update
    def partial_update(self, request, *args, **kwargs):
        student = self.get_object()
        serializer = self.get_serializer(student, data=request.data, partial=True)
        if serializer.is_valid():
            student = serializer.save()
            return Response({
                "message": "Student partially updated (PATCH)",
                "student": serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # DELETE - Delete Student
    def destroy(self, request, *args, **kwargs):
        student = self.get_object()
        student.delete()
        return Response({"message": "Student deleted successfully."}, status=status.HTTP_204_NO_CONTENT)
