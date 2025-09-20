from django.db import transaction
from .models import Registration, Subject

class RegistrationError(Exception):
    """ขว้างข้อความผิดพลาดของกฎธุรกิจ เพื่อนำไปแสดงใน UI"""

def ensure_age_over_15(student):
    if student.age < 15:
        raise RegistrationError("อายุไม่ถึง 15 ปี ไม่สามารถลงทะเบียนได้")

def ensure_prereq(student, subject: Subject):
    if not subject.prereq_code:
        return
    try:
        prereq = Subject.objects.get(code=subject.prereq_code)
    except Subject.DoesNotExist:
        raise RegistrationError("รหัสวิชาบังคับก่อนไม่ถูกต้องในข้อมูลวิชา")
    # ต้องมีระเบียนที่มีเกรด (แปลว่าผ่านแล้ว)
    has_grade = (Registration.objects
             .filter(student=student, subject=prereq)
             .exclude(grade__isnull=True).exclude(grade="")   # กันค่าว่าง
             .exists())
    if not has_grade:
        raise RegistrationError(f"ต้องผ่านวิชาบังคับก่อน ({subject.prereq_code}) ก่อนลงวิชานี้")

def ensure_capacity(subject: Subject):
    if subject.max_seats == -1:
        return
    current = Registration.objects.filter(subject=subject).count()
    if current >= subject.max_seats:
        raise RegistrationError("วิชานี้เต็มแล้ว")

def ensure_not_duplicate(student, subject: Subject):
    if Registration.objects.filter(student=student, subject=subject).exists():
        raise RegistrationError("คุณได้ลงวิชานี้แล้ว")

@transaction.atomic
def register_student_to_subject(student, subject: Subject):
    """ธุรกรรมการลงทะเบียน — รวมกฎธุรกิจไว้จุดเดียว"""
    ensure_age_over_15(student)
    ensure_prereq(student, subject)
    ensure_capacity(subject)
    ensure_not_duplicate(student, subject)
    return Registration.objects.create(student=student, subject=subject)
