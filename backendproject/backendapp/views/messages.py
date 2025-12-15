from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from backendapp.serializers.messages_serializer import MessageSerializer
from backendapp.models.models import Message, Teacher, Parent

class MessageViewSet(viewsets.ModelViewSet):
    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'teacher':
            try:
                teacher = user.teacher_profile
                return Message.objects.filter(sender=teacher)
            except Teacher.DoesNotExist:
                return Message.objects.none()
        elif user.role == 'parent':
            try:
                parent = user.parent_profile
                return Message.objects.filter(receiver=parent)
            except Parent.DoesNotExist:
                return Message.objects.none()
        return Message.objects.none()

    def list(self, request, *args, **kwargs):
        messages = self.get_queryset()
        serializer = self.get_serializer(messages, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def create(self, request, *args, **kwargs):
        user = request.user
        if user.role != 'teacher':
            return Response(
                {"error": "Only teachers can send messages."},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            teacher = user.teacher_profile
        except Teacher.DoesNotExist:
            return Response({"error": "Teacher profile not found."}, status=status.HTTP_400_BAD_REQUEST)

        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save(sender=teacher)
            return Response(
                {
                    "message": "Message created successfully",
                    "message_data": serializer.data
                },
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
