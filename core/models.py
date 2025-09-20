from django.db import models
from django.core.validators import MinValueValidator, EmailValidator
from datetime import date

from .validators import (
    validate_student_code,
    validate_subject_code,
    validate_seat_value,
)

# ---------------- Models ----------------

TITLE_CHOICES = [
    ("นาย", "นาย"),
    ("นางสาว", "นางสาว"),
    ("นาง", "นาง"),
]

class Student(models.Model):
    # 8 หลักขึ้นต้น 69
    student_code = models.CharField(
        max_length=8, unique=True,
        validators=[validate_student_code],
        verbose_name="รหัสนักเรียน",
    )
    title = models.CharField(max_length=10, choices=TITLE_CHOICES, blank=True, null=True, verbose_name="คำนำหน้า")
    first_name = models.CharField(max_length=100, verbose_name="ชื่อ")
    last_name  = models.CharField(max_length=100, verbose_name="นามสกุล")
    dob        = models.DateField(verbose_name="วันเกิด (ค.ศ.)")
    school     = models.CharField(max_length=200, blank=True, verbose_name="โรงเรียนปัจจุบัน")
    email      = models.EmailField(blank=True, validators=[EmailValidator()], verbose_name="อีเมลที่ใช้ติดต่อ")

    def __str__(self):
        return f"{self.student_code} - {self.first_name} {self.last_name}"

    @property
    def age(self) -> int:
        today = date.today()
        return today.year - self.dob.year - ((today.month, today.day) < (self.dob.month, self.dob.day))


class Teacher(models.Model):
    """
    ตารางครู (ตัวเลือก) — ไม่ได้บังคับโดยข้อสอบ
    เก็บไว้เพื่อความสมบูรณ์ของระบบ/การค้นหา (Subject.teacher เป็น optional)
    """
    name  = models.CharField(max_length=200, verbose_name="ชื่ออาจารย์")
    email = models.EmailField(blank=True, null=True)

    def __str__(self):
        return self.name


class Subject(models.Model):
    # 8 หลัก เริ่มด้วย 0550 หรือ 9069
    code = models.CharField(
        max_length=8, unique=True,
        validators=[validate_subject_code],
        verbose_name="รหัสวิชา",
    )
    name         = models.CharField(max_length=200, verbose_name="ชื่อวิชา")
    credit       = models.PositiveIntegerField(validators=[MinValueValidator(1)], verbose_name="หน่วยกิต")
    teacher_name = models.CharField(max_length=200, verbose_name="ผู้สอน (เก็บเป็นชื่อข้อความ)")
    prereq_code  = models.CharField(
        max_length=8, blank=True, null=True,
        validators=[validate_subject_code],
        verbose_name="รหัสวิชาบังคับก่อน",
    )
    # -1 = ไม่จำกัด
    max_seats = models.IntegerField(default=-1, validators=[validate_seat_value],
                                    verbose_name="จำนวนสูงสุด (-1 = ไม่จำกัด)")

    teacher = models.ForeignKey(
        Teacher, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="subjects", verbose_name="ผู้สอน (อ้างอิงครู)",
    )

    def __str__(self):
        return f"{self.code} {self.name}"

    def current_seats(self) -> int:
        # ไม่เก็บคอลัมน์จำนวนลงทะเบียนปัจจุบัน — คำนวณจากตาราง Registration เพื่อเลี่ยงข้อมูลซ้ำซ้อน
        return self.registrations.count()


class Registration(models.Model):
    """
    ตารางเชื่อม นักเรียน-วิชา + เกรด
    """
    GRADE_CHOICES = [(g, g) for g in ["A", "B+", "B", "C+", "C", "D+", "D", "F"]]

    student = models.ForeignKey(Student, on_delete=models.CASCADE,
                                related_name="registrations", verbose_name="นักเรียน")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE,
                                related_name="registrations", verbose_name="วิชา")
    grade   = models.CharField(max_length=2, choices=GRADE_CHOICES,
                               blank=True, null=True, verbose_name="เกรด")

    class Meta:
        unique_together = ("student", "subject")
        verbose_name = "การลงทะเบียน"
        verbose_name_plural = "การลงทะเบียน"

    def __str__(self):
        return f"{self.student.student_code} -> {self.subject.code} ({self.grade or '-'})"
