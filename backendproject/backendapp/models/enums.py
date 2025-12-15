from enum import Enum

# Enum for Gender
class GenderEnum(Enum):
    MALE = 'male'
    FEMALE = 'female'
    OTHER = 'other'

    @classmethod
    def choices(cls):
        return [(key.name, key.value) for key in cls]


# Enum for Role
class RoleEnum(Enum):
    STUDENT = 'student'
    PARENT = 'parent'
    TEACHER = 'teacher'
    ADMIN = 'admin'

    @classmethod
    def choices(cls):
        return [(key.name, key.value) for key in cls]


# Enum for Subject Type
class SubjectTypeEnum(Enum):
    CORE = 'core'
    ELECTIVE = 'elective'

    @classmethod
    def choices(cls):
        return [(key.name, key.value) for key in cls]


# Enum for Subject Status
class SubjectStatusEnum(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'

    @classmethod
    def choices(cls):
        return [(key.name, key.value) for key in cls]


# Enum for Result Status
class ResultStatusEnum(Enum):
    PASS = 'pass'
    FAIL = 'fail'

    @classmethod
    def choices(cls):
        return [(key.name, key.value) for key in cls]


# Enum for Attendance Status
class AttendanceStatusEnum(Enum):
    PRESENT = 'present'
    ABSENT = 'absent'

    @classmethod
    def choices(cls):
        return [(key.name, key.value) for key in cls]


# Enum for Assignment Status
class AssignmentStatusEnum(Enum):
    PENDING = 'pending'
    COMPLETED = 'completed'

    @classmethod
    def choices(cls):
        return [(key.name, key.value) for key in cls]


# Enum for Sections
class SectionEnum(Enum):
    A = 'A'
    B = 'B'
    C = 'C'
    D = 'D'

    @classmethod
    def choices(cls):
        return [(key.name, key.value) for key in cls]


# Enum for Event Status
class EventStatusEnum(Enum):
    UPCOMING = 'upcoming'
    COMPLETED = 'completed'
    CANCELLED = 'cancelled'

    @classmethod
    def choices(cls):
        return [(key.name, key.value) for key in cls]


# Enum for Announcement Status
class AnnouncementStatusEnum(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'

    @classmethod
    def choices(cls):
        return [(key.name, key.value) for key in cls]


# Enum for Message Status
class MessageStatusEnum(Enum):
    SENT = 'sent'
    READ = 'read'
    ARCHIVED = 'archived'

    @classmethod
    def choices(cls):
        return [(key.name, key.value) for key in cls]
