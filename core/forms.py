
from django import forms
from .models import Student, Subject, Registration

class StudentChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj: Student) -> str:
        t = obj.title or ""   # กัน None
        return f"{obj.student_code} - {t}{obj.first_name} {obj.last_name}"

class StudentSelectForm(forms.Form):
    student = StudentChoiceField(
        queryset=Student.objects.order_by("student_code"),
        label="เลือกนักเรียน"
    )

class SubjectSearchForm(forms.Form):
    q = forms.CharField(label="ค้นหา", required=False)

class AdminLoginForm(forms.Form):
    username = forms.CharField(label="ชื่อผู้ใช้ (แอดมิน)")
    password = forms.CharField(label="รหัสผ่าน", widget=forms.PasswordInput)

class GradeForm(forms.ModelForm):
    class Meta:
        model = Registration
        fields = ["grade"]