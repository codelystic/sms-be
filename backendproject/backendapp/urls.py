from django.urls import path, include
from rest_framework.routers import DefaultRouter
from backendapp.views.students import StudentViewSet
from backendapp.views.teachers import TeacherViewSet
from backendapp.views.parents import ParentViewSet
from backendapp.views.classes import ClassroomViewSet
from backendapp.views.subjects import SubjectViewSet
from backendapp.views.exams import ExamViewSet
from backendapp.views.lessons import LessonViewSet
from backendapp.views.assignments import AssignmentViewSet
from backendapp.views.attendance import AttendanceViewSet
from backendapp.views.results import ResultViewSet
from backendapp.views.messages import MessageViewSet
from backendapp.views.events import EventViewSet
from backendapp.views.announcements import AnnouncementViewSet
from backendapp.views.users import UserViewSet , CustomLoginView


router = DefaultRouter()
router.register(r'students', StudentViewSet)
router.register(r'teachers', TeacherViewSet)
router.register(r'parents', ParentViewSet)
router.register(r'classes', ClassroomViewSet)
router.register(r'subjects', SubjectViewSet, basename='subjects')
router.register(r'exams', ExamViewSet)  
router.register(r'lessons', LessonViewSet)
router.register(r'assignments', AssignmentViewSet)  
router.register(r'attendance', AttendanceViewSet)  
router.register(r'results', ResultViewSet)
router.register(r'messages', MessageViewSet)
router.register(r'events', EventViewSet)
router.register(r'announcements', AnnouncementViewSet, basename='announcements')
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
    path('login/', CustomLoginView.as_view(), name='custom_login'),
]
                

