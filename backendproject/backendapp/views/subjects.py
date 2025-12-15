from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q

from backendapp.models.models import Subject, Teacher, Student, Parent
from backendapp.serializers.subjects_serializer import SubjectSerializer
from backendapp.auth.custom_jwt_auth import CustomJWTAuthentication


class SubjectPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 100


class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    pagination_class = SubjectPagination
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        user = request.user
        print(f"👤 User: {user}")
        role = user.role.lower()
        print(f"👤 Role: {role}")
        search_query = request.query_params.get("search")

        if role == "admin":
            subjects = Subject.objects.all()
            print(f"🔎 Admin listing all subjects."
                  f" Total subjects: {subjects.count()}")
        elif role == "teacher":
            try:
                teacher = Teacher.objects.get(user=user)
                subjects = teacher.subjects.all()
            except Teacher.DoesNotExist:
                return Response({"detail": "Teacher not found."}, status=status.HTTP_404_NOT_FOUND)
        elif role == "student":
            try:
                student = Student.objects.get(user=user)
                if student.classroom:
                    subjects = student.classroom.subjects.all()
                else:
                    return Response({"detail": "Student not enrolled in any class."}, status=status.HTTP_404_NOT_FOUND)
            except Student.DoesNotExist:
                return Response({"detail": "Student not found."}, status=status.HTTP_404_NOT_FOUND)
        elif role == "parent":
            try:
                parent = Parent.objects.get(user=user)
                children = parent.students.all()
                classrooms = [child.classroom for child in children if child.classroom]
                subjects = Subject.objects.filter(classroom__in=classrooms, subject_status='active').distinct()
            except Parent.DoesNotExist:
                return Response({"detail": "Parent not found."}, status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({"detail": f"Invalid role: '{role}'."}, status=status.HTTP_400_BAD_REQUEST)

        if search_query:
            subjects = subjects.filter(
                Q(subject_name__icontains=search_query) |
                Q(subject_code__icontains=search_query)
            )

        page = self.paginate_queryset(subjects)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(subjects, many=True)
        print(f"🔎 Admin listing all subjects. Total subjects: {serializer.data}")
        return Response(serializer.data, status=status.HTTP_200_OK)

    def create(self, request, *args, **kwargs):
        try:
            print("📥 Received request to create a new subject.")
            print(f"Request data: {request.data}")

            serializer = self.get_serializer(data=request.data)

            if serializer.is_valid():
                subject = serializer.save()
                return Response({
                    "message": "Subject created successfully",
                    "subject": SubjectSerializer(subject).data
                }, status=status.HTTP_201_CREATED)

            print("❌ Subject creation failed. Errors:", serializer.errors)
            return Response({
                "message": "Failed to create subject",
                "errors": serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            print("🔥 Exception occurred while creating subject:", str(e))
            return Response({
                "message": "An unexpected error occurred while creating the subject.",
                "error": str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


    def retrieve(self, request, *args, **kwargs):
        subject = self.get_object()
        serializer = SubjectSerializer(subject, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    def update(self, request, *args, **kwargs):
        subject = self.get_object()
        serializer = self.get_serializer(subject, data=request.data)
        if serializer.is_valid():
            subject = serializer.save()
            return Response({
                "message": "Subject updated successfully (PUT)",
                "subject": SubjectSerializer(subject).data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def partial_update(self, request, *args, **kwargs):
        subject = self.get_object()
        serializer = self.get_serializer(subject, data=request.data, partial=True)
        if serializer.is_valid():
            subject = serializer.save()
            return Response({
                "message": "Subject partially updated (PATCH)",
                "subject": SubjectSerializer(subject).data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, *args, **kwargs):
        subject = self.get_object()
        subject.delete()
        return Response({"message": "Subject deleted successfully."}, status=status.HTTP_204_NO_CONTENT)
