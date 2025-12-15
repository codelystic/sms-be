from rest_framework import viewsets, status
from rest_framework.response import Response
from django.contrib.auth.models import User
from backendapp.serializers.results_serializer import ResultSerializer
from backendapp.models.models import Result, Student, Teacher, Parent
from rest_framework.pagination import PageNumberPagination

class ResultPagination(PageNumberPagination):
    page_size = 1 
    page_size_query_param = 'page_size'
    max_page_size = 100

class ResultViewSet(viewsets.ModelViewSet):
    queryset = Result.objects.all()
    serializer_class = ResultSerializer
    pagination_class = ResultPagination

    
    def list(self, request, *args, **kwargs):
        username = request.query_params.get('username', '').strip()
        print(f"🔎 Username received: {username}")

        if not username:
            return Response({"detail": "Username query parameter is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(username=username)
            role = user.role.lower()  # Assuming role is a field on the User model
            print(f"👤 User found: {user}, Role: {role}")
        except User.DoesNotExist:
            return Response({"detail": f"User '{username}' not found."}, status=status.HTTP_404_NOT_FOUND)

        
        if role == "admin":
            results = Result.objects.all()

        elif role == "teacher":
            try:
                teacher = Teacher.objects.get(user=user)
                students = teacher.students.all()  # Assuming a teacher has a Many-to-Many relation with students
                results = Result.objects.filter(student__in=students).distinct()
            except Teacher.DoesNotExist:
                return Response({"detail": "Teacher data not found."}, status=status.HTTP_404_NOT_FOUND)

        elif role == "student":
            try:
                student = Student.objects.get(user=user)
                results = Result.objects.filter(student=student)
            except Student.DoesNotExist:
                return Response({"detail": "Student data not found."}, status=status.HTTP_404_NOT_FOUND)

        elif role == "parent":
            try:
                parent = Parent.objects.get(user=user)
                children = parent.children.all()
                results = Result.objects.filter(student__in=children).distinct()
            except Parent.DoesNotExist:
                return Response({"detail": "Parent data not found."}, status=status.HTTP_404_NOT_FOUND)

        else:
            return Response({"detail": f"Invalid role: '{role}'."}, status=status.HTTP_400_BAD_REQUEST)

        print(f"📄 Results returned: {[r.score for r in results]}")

    
        page = self.paginate_queryset(results)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(results, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    
    def create(self, request, *args, **kwargs):
        print("📥 Received request to create a new result.")
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            result_instance = serializer.save()
            print(f"✅ Result created successfully: {result_instance}")
            return Response(
                {
                    "message": "Result created successfully",
                    "result": ResultSerializer(result_instance).data
                },
                status=status.HTTP_201_CREATED
            )
        print(f"❌ Result creation failed: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


