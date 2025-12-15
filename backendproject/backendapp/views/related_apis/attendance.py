from rest_framework import viewsets, status
from rest_framework.response import Response
from backendapp.serializers.attendance_serializer import AttendanceSerializer
from backendapp.models import Attendance
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404


class AttendancePagination(PageNumberPagination):
    page_size = 1
    page_size_query_param = 'limit'
    max_page_size = 100


class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer
    pagination_class = AttendancePagination

    # GET with pagination and filtering by teacher_id
    def list(self, request, *args, **kwargs):
        teacher_id = request.query_params.get('teacher_id')
        if not teacher_id:
            return Response(
                {"detail": "teacher_id query parameter is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        attendances = self.queryset.filter(teacher_id=teacher_id).order_by('-date')
        page = self.paginate_queryset(attendances)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(attendances, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # POST to create attendance
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            attendance = serializer.save()
            return Response(
                {
                    "message": "Attendance created successfully",
                    "attendance": AttendanceSerializer(attendance).data
                },
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
