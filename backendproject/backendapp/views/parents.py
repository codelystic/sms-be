from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from django.contrib.auth.hashers import make_password

from backendapp.auth.custom_jwt_auth import CustomJWTAuthentication
from backendapp.models.models import User, Parent, Student, Teacher
from backendapp.models.enums import RoleEnum
from backendapp.serializers.parents_serializer import ParentSerializer


class ParentPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 100


class ParentViewSet(viewsets.ModelViewSet):
    queryset = Parent.objects.all()
    serializer_class = ParentSerializer
    pagination_class = ParentPagination
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated]

    # GET - List Parents
    def list(self, request, *args, **kwargs):
        user = request.user
        role = user.role.lower()
        search_query = request.query_params.get("search")

        if role == "admin":
            parents = Parent.objects.all()
        elif role == "parent":
            try:
                parent = Parent.objects.get(user=user)
                parents = Parent.objects.filter(id=parent.id)
            except Parent.DoesNotExist:
                return Response({"detail": "Parent data not found."}, status=status.HTTP_404_NOT_FOUND)
        elif role == "student":
            try:
                student = Student.objects.get(user=user)
                parents = Parent.objects.filter(children=student).distinct()
            except Student.DoesNotExist:
                return Response({"detail": "Student data not found."}, status=status.HTTP_404_NOT_FOUND)
        elif role == "teacher":
            try:
                teacher = Teacher.objects.get(user=user)
                students = Student.objects.filter(classroom__teachers=teacher)
                parents = Parent.objects.filter(children__in=students).distinct()
            except Teacher.DoesNotExist:
                return Response({"detail": "Teacher data not found."}, status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({"detail": f"Invalid role: '{role}'."}, status=status.HTTP_400_BAD_REQUEST)

        if search_query:
            parents = parents.filter(
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query) |
                Q(email__icontains=search_query)
            )

        page = self.paginate_queryset(parents)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(parents, many=True)
        return Response(serializer.data)

    # POST - Create Parent
    def create(self, request, *args, **kwargs):
        data = request.data
        print("Incoming Data:", data)

        username = data.get("username")
        password = data.get("password")
        first_name = data.get("first_name")
        last_name = data.get("last_name")
        email = data.get("email")
        phone = data.get("phone_number")


        # Validation
        missing_fields = []
        for field in ["username", "password", "first_name", "last_name", "email", "phone", "dob"]:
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
                role=RoleEnum.PARENT.value
            )

            # Create parent profile
            parent = Parent.objects.create(
                user=user,
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone_number=phone
            )

            serializer = self.get_serializer(parent)
            return Response({
                "message": "Parent created successfully",
                "parent": serializer.data
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            print("Create error:", e)
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    # GET - Retrieve Single Parent
    def retrieve(self, request, *args, **kwargs):
        parent = self.get_object()
        serializer = self.get_serializer(parent)
        return Response(serializer.data)

    # PUT - Full Update
    def update(self, request, *args, **kwargs):
        parent = self.get_object()
        serializer = self.get_serializer(parent, data=request.data)
        if serializer.is_valid():
            parent = serializer.save()
            return Response({
                "message": "Parent updated successfully (PUT)",
                "parent": serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # PATCH - Partial Update
    def partial_update(self, request, *args, **kwargs):
        parent = self.get_object()
        serializer = self.get_serializer(parent, data=request.data, partial=True)
        if serializer.is_valid():
            parent = serializer.save()
            return Response({
                "message": "Parent partially updated (PATCH)",
                "parent": serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # DELETE - Delete Parent
    def destroy(self, request, *args, **kwargs):
        parent = self.get_object()
        parent.delete()
        return Response({"message": "Parent deleted successfully."}, status=status.HTTP_204_NO_CONTENT)
