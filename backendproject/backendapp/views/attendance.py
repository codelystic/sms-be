from rest_framework import viewsets, permissions, status
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.response import Response
from backendapp.models.models import Attendance, Teacher, Student, Parent, Subject
from backendapp.serializers.attendance_serializer import AttendanceSerializer
from rest_framework.permissions import IsAuthenticated

class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer
    authentication_classes = [JWTAuthentication, SessionAuthentication, BasicAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        classroom_id = self.request.query_params.get('classroom_id')

        if not classroom_id:
            raise Exception("Missing required query parameter: 'classroom_id'")

        queryset = Attendance.objects.filter(student__classroom_id=classroom_id)

        if hasattr(user, 'student'):
            queryset = queryset.filter(student=user.student)
        elif hasattr(user, 'teacher'):
            teacher_classrooms = user.teacher.classrooms.values_list('id', flat=True)
            if int(classroom_id) not in teacher_classrooms:
                return Attendance.objects.none()
            queryset = queryset.filter(student__classroom_id=classroom_id)

        return queryset

    def create(self, request, *args, **kwargs):
        students = request.data.get("students")
        subject_id = request.data.get("subject")
        date = request.data.get("attendance_date")
        status_value = request.data.get("attendance_status", "present")

        if not students or not isinstance(students, list):
            return Response({"detail": "'students' must be a list of student IDs."},
                            status=status.HTTP_400_BAD_REQUEST)

        created = []
        errors = []

        for student_id in students:
            data = {
                "student": student_id,
                "subject": subject_id,
                "attendance_date": date,
                "attendance_status": status_value
            }
            serializer = self.get_serializer(data=data)
            if serializer.is_valid():
                attendance = serializer.save()
                created.append(AttendanceSerializer(attendance).data)
            else:
                errors.append({f"student_id: {student_id}": serializer.errors})

        if errors:
            return Response({
                "message": "Some records could not be saved.",
                "saved": created,
                "errors": errors
            }, status=status.HTTP_207_MULTI_STATUS)

        return Response({
            "message": "All attendance records created successfully.",
            "attendances": created
        }, status=status.HTTP_201_CREATED)
