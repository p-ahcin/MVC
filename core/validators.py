import re
from django.core.exceptions import ValidationError

def validate_student_code(value: str):
    if not re.fullmatch(r"69\d{6}", value or ""):
        raise ValidationError("รหัสนักเรียนต้องขึ้นต้นด้วย 69 และยาว 8 หลัก")

def validate_subject_code(value: str):
    if not re.fullmatch(r"(0550|9069)\d{4}", value or ""):
        raise ValidationError("รหัสวิชาต้องยาว 8 หลัก และขึ้นต้นด้วย 0550 หรือ 9069")

def validate_seat_value(value: int):
    if value == -1 or value > 0:
        return
    raise ValidationError("จำนวนที่นั่งต้องมากกว่า 0 หรือ -1 หากไม่จำกัด")
