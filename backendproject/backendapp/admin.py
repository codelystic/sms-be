from django.contrib import admin
from backendapp.models.models import (
    Student,
    Parent,
    Teacher,
    Classroom,
    Subject,
    Lesson,
    Exam,
    Result,
    Attendance,
    Assignment,
    Event,
    Message,
    Announcement,
    User
)

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'first_name',
        'last_name',
        'email',
        'date_of_birth',
        'fee',
        'date_of_admission',
        'date_of_withdrawal',
        'get_class_name',
    )
    search_fields = (
        'first_name',
        'last_name',
        'email',
        'student_code',
    )


    def get_class_name(self, obj):
        return obj.classroom.class_name if obj.classroom else "-"
    get_class_name.short_description = 'Class'

@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = ('id', 'first_name', 'last_name', 'email')
    search_fields = ('first_name', 'last_name', 'email')

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('id', 'first_name', 'last_name', 'email', 'date_of_birth', 'CNIC', 'address', 'joining_date','description','qualification', 'salary', 'email')
    search_fields = ('first_name', 'last_name', 'email')
    

@admin.register(Classroom)
class ClassAdmin(admin.ModelAdmin):
    list_display = ('id', 'class_name', 'section', 'class_teacher')
    search_fields = ('class_name', 'section')

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'subject_name',
        'subject_code',
        'subject_type',
        'subject_status',
        'teacher',
        'get_class_name',
        'textbook_url',
    )
    search_fields = ('subject_name', 'subject_code', 'description')
    list_filter = ('subject_type', 'subject_status', 'classroom')

    def get_class_name(self, obj):
        return obj.classroom.name if obj.classroom else '-'
    get_class_name.short_description = 'Classroom'


    def get_class_name(self, obj):
        return obj.classroom.class_name if obj.classroom else "-"
    get_class_name.short_description = 'Class'

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('id', 'lesson_name', 'lesson_date', 'subject', 'get_class_name', 'created_at')
    search_fields = ('lesson_name',)

    def get_class_name(self, obj):
        return obj.classroom.class_name if obj.classroom else "-"
    get_class_name.short_description = 'Class'

@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ('id', 'exam_name', 'exam_date', 'subject', 'get_class_name')
    search_fields = ('exam_name',)

    def get_class_name(self, obj):
        return obj.classroom.class_name if obj.classroom else "-"
    get_class_name.short_description = 'Class'

@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'subject', 'exam', 'marks_obtained', 'total_marks', 'result_status')

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'subject', 'attendance_date', 'attendance_status')

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'assignment_name', 'assignment_due_date', 'assignment_status', 'subject')
    search_fields = ('assignment_name',)

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('id', 'event_name', 'event_date', 'event_time', 'event_location', 'created_at')
    search_fields = ('event_name',)

@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'created_at')
    search_fields = ('title',)

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'subject', 'sender', 'receiver', 'sent_at', 'read_at')
    search_fields = ('subject',)

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'role', 'gender')
    search_fields = ('username',)
    list_filter = ('role', 'gender')
