from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from backendapp.auth.custom_jwt_auth import CustomJWTAuthentication
from backendapp.models.models import Announcement, Teacher, Student, Parent
from backendapp.serializers.announcements_serializer import AnnouncementSerializer


class AnnouncementViewSet(viewsets.ViewSet):
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def list(self, request):
        user = request.user
        role = user.role.lower()
        print(f"Authenticated User: {user.username}, Role: {role}")

        announcements = []

        try:
            if role == "teacher":
                teacher = Teacher.objects.get(user=user)
                classrooms = teacher.classrooms.all()
                announcements = Announcement.objects.filter(classroom__in=classrooms)

            elif role == "student":
                student = Student.objects.get(user=user)
                if student.classroom:
                    announcements = Announcement.objects.filter(classroom=student.classroom)
                else:
                    return Response(
                        {"detail": "Student is not enrolled in any classroom."},
                        status=status.HTTP_404_NOT_FOUND
                    )

            elif role == "parent":
                parent = Parent.objects.get(user=user)
                classrooms = parent.students.values_list("classroom", flat=True)
                announcements = Announcement.objects.filter(classroom__in=classrooms)

            else:
                return Response(
                    {"detail": f"Announcements not available for role: '{role}'."},
                    status=status.HTTP_403_FORBIDDEN
                )

            serializer = AnnouncementSerializer(announcements, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except (Teacher.DoesNotExist, Student.DoesNotExist, Parent.DoesNotExist):
            return Response(
                {"detail": f"{role.capitalize()} data not found."},
                status=status.HTTP_404_NOT_FOUND
            )
