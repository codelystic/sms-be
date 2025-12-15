import uuid
from django.db import models
from .enums import GenderEnum, RoleEnum, SubjectTypeEnum, SubjectStatusEnum, ResultStatusEnum, AttendanceStatusEnum, AssignmentStatusEnum, SectionEnum, AnnouncementStatusEnum, MessageStatusEnum, EventStatusEnum

class User(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=128)
    gender = models.CharField(max_length=10, choices=GenderEnum.choices(), default=GenderEnum.MALE.value)
    role = models.CharField(max_length=10, choices=RoleEnum.choices(), default=RoleEnum.STUDENT.value)

    def __str__(self):
        return f"{self.username} ({self.role})"

    @property
    def is_authenticated(self):
        return True 

class Teacher(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    first_name = models.CharField(max_length=50)
    teacher_code = models.CharField(max_length=10, unique=True, blank=True)
    last_name = models.CharField(max_length=50)
    CNIC = models.CharField(max_length=15, unique=True)
    phone_number = models.CharField(max_length=20, unique=True)
    email = models.EmailField(unique=True)
    joining_date = models.DateField()
    date_of_birth = models.DateField()
    assigned_class = models.ForeignKey('Classroom', on_delete=models.SET_NULL, null=True, blank=True, related_name='class_teachers')
    assigned_subjects = models.ManyToManyField('Subject', blank=True, related_name='subject_teachers')
    experience_years = models.PositiveIntegerField(default=0)
    qualification = models.CharField(max_length=100)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    address = models.TextField()
    description = models.TextField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.teacher_code:
            last_teacher = (
                Teacher.objects.filter(teacher_code__startswith="T")
                .order_by("-teacher_code")
                .first()
            )
            if last_teacher and last_teacher.teacher_code[1:].isdigit():
                last_number = int(last_teacher.teacher_code[1:])
                new_number = last_number + 1
            else:
                new_number = 1
            self.teacher_code = f"T{new_number:03d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.email} ({self.CNIC})"


class Classroom(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class_name = models.CharField(max_length=50)

    section = models.CharField(
        max_length=1,
        choices=SectionEnum.choices(),
        default=SectionEnum.A.value
    )

    class_teacher = models.ForeignKey(
        'Teacher',
        on_delete=models.SET_NULL,
        null=True,
        related_name='classrooms'
    )

    description = models.TextField(blank=True, null=True)
    room = models.CharField(max_length=50, blank=True, null=True)

    # Upload image of schedule
    schedule_image = models.ImageField(
        upload_to='class_schedules/',
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.class_name} - {self.section}"

class Student(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.OneToOneField(
        "User",
        on_delete=models.CASCADE,
        related_name="student_profile",
        null=True,
        blank=True,
    )

    student_code = models.CharField(max_length=10, unique=True, null=True, blank=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20)
    date_of_birth = models.DateField()
    address = models.TextField()

    classroom = models.ForeignKey(
        "Classroom", on_delete=models.PROTECT, related_name="students"
    )

    fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    date_of_admission = models.DateField(null=True, blank=True)
    date_of_withdrawal = models.DateField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.student_code:
            last_student = (
                Student.objects.filter(student_code__startswith="S")
                .order_by("-student_code")
                .first()
            )
            if last_student and last_student.student_code[1:].isdigit():
                last_number = int(last_student.student_code[1:])
                new_number = last_number + 1
            else:
                new_number = 1
            self.student_code = f"S{new_number:03d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Parent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = (
        models.OneToOneField(
            "User", on_delete=models.CASCADE, related_name="parent_profile"
        ),
    )
    parent_code = models.CharField(max_length=10, unique=True, blank=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20)
    students = models.ManyToManyField(Student, related_name='parents', blank=True)

    def save(self, *args, **kwargs):
        if not self.parent_code:
            last_parent = (
                Parent.objects.filter(parent_code__startswith="P")
                .order_by("-parent_code")
                .first()
            )
            if last_parent and last_parent.parent_code[1:].isdigit():
                last_number = int(last_parent.parent_code[1:])
                new_number = last_number + 1
            else:
                new_number = 1
            self.parent_code = f"P{new_number:03d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class Subject(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    subject_name = models.CharField(max_length=50)
    subject_code = models.CharField(max_length=10, unique=True)

    description = models.TextField(blank=True, null=True)
    textbook_url = models.URLField(blank=True, null=True)

    subject_type = models.CharField(
        max_length=20,
        choices=SubjectTypeEnum.choices(),
        default=SubjectTypeEnum.CORE.value
    )

    subject_status = models.CharField(
        max_length=20,
        choices=SubjectStatusEnum.choices(),
        default=SubjectStatusEnum.ACTIVE.value
    )

    # Assigned teacher of the subject

    teacher = models.ForeignKey(
    'Teacher',
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name='subjects_assigned'  
)

    # Assigned classroom of the subject
    classroom = models.ForeignKey(
        'Classroom',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='classroom_subjects'
    )

    def __str__(self):
        return f"{self.subject_name} ({self.subject_code})"


class Lesson(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lesson_name = models.CharField(max_length=50)
    lesson_date = models.DateField()
    subject = models.ForeignKey('Subject', on_delete=models.CASCADE, related_name='lessons')
    classroom = models.ForeignKey('Classroom', on_delete=models.CASCADE, related_name='lessons')
    teacher = models.ForeignKey('Teacher', on_delete=models.CASCADE, related_name='lessons', null=True, blank=True)  # if you have a Teacher model
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.lesson_name}"

class Goal(models.Model):
    """One-to-One with a Lesson to describe its main goal and related objectives."""
    lesson = models.OneToOneField(Lesson, on_delete=models.CASCADE, related_name='goals')
    description = models.TextField()

    def __str__(self):
        return f"Goal for {self.lesson}"

class Objective(models.Model):
    """Objectives related to a Goal."""
    goal = models.ForeignKey(Goal, on_delete=models.CASCADE, related_name='objectives')
    objective = models.TextField()

    def __str__(self):
        return f"Objective of {self.goal.lesson}"

class Topic(models.Model):
    """Topics covered in a Lesson."""
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='topics')
    topic = models.TextField()

    def __str__(self):
        return f"Topic in {self.lesson}"

class Video(models.Model):
    """Video resources related to a Lesson."""
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='videos')
    title = models.TextField()
    url = models.URLField(blank=True, null=True)

    def __str__(self):
        return f"Video {self.title} for {self.lesson}"

class Exam(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    exam_name = models.CharField(max_length=50)
    exam_date = models.DateField()
    subject = models.ForeignKey(
        Subject, on_delete=models.CASCADE, related_name='exams'
    )
    classroom = models.ForeignKey(
        Classroom, on_delete=models.CASCADE, related_name='exams'
    )

    def __str__(self):
        return f"{self.exam_name}"


class Result(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name='results'
    )
    subject = models.ForeignKey(
        Subject, on_delete=models.CASCADE
    )
    exam = models.ForeignKey(
        Exam, on_delete=models.CASCADE
    )
    marks_obtained = models.IntegerField()
    total_marks = models.IntegerField()
    result_status = models.CharField(max_length=20, choices=ResultStatusEnum.choices(), default=ResultStatusEnum.PASS.value)

    def __str__(self):
        return f"{self.student} - {self.subject}"


class Attendance(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name='attendance_records'
    )
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    attendance_date = models.DateField()
    attendance_status = models.CharField(
        max_length=20,
        choices=AttendanceStatusEnum.choices(),
        default=AttendanceStatusEnum.PRESENT.value
    )

    def __str__(self):
        return f"{self.student} - {self.attendance_date}"

    @property
    def classroom(self):
        return self.student.classroom


class Assignment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    assignment_name = models.CharField(max_length=50)
    assignment_description = models.TextField()
    assignment_due_date = models.DateField()
    assignment_status = models.CharField(
        max_length=20,
        choices=AssignmentStatusEnum.choices(),
        default=AssignmentStatusEnum.PENDING.value
    )
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='assignments',
        null=True,  # Optional: allow assignment without a lesson
        blank=True
    )

    def __str__(self):
        return f"{self.assignment_name}"


class Event(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event_name = models.CharField(max_length=50)
    event_date = models.DateField()
    event_time = models.TimeField()
    event_location = models.CharField(max_length=100)
    event_status = models.CharField(max_length=20, choices=EventStatusEnum.choices(), default=EventStatusEnum.UPCOMING.value)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.event_name}"


class Announcement(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=100)
    description = models.TextField()
    announcement_status = models.CharField(max_length=20, choices=AnnouncementStatusEnum.choices(), default=AnnouncementStatusEnum.ACTIVE.value)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    classroom = models.ForeignKey(
        Classroom, on_delete=models.CASCADE, related_name='announcements', null=True, blank=True
    )

    def __str__(self):
        return f"{self.title}"


class Message(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sender = models.ForeignKey(
        Teacher, on_delete=models.CASCADE, related_name='sent_messages'
    )
    receiver = models.ForeignKey(
        Parent, on_delete=models.CASCADE, related_name='received_messages'
    )
    subject = models.CharField(max_length=100)
    message_body = models.TextField()
    message_status = models.CharField(max_length=20, choices=MessageStatusEnum.choices(), default=MessageStatusEnum.SENT.value)
    sent_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.subject}"
