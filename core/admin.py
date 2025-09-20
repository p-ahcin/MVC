
from django.contrib import admin
from .models import Student, Teacher, Subject, Registration
admin.site.register(Teacher)
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_code","first_name","last_name","school","email","dob")
    search_fields = ("student_code","first_name","last_name","school","email")

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("code","name","credit","teacher_name","prereq_code","max_seats")
    search_fields = ("code","name","teacher_name")

@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ("student","subject","grade")
    list_filter = ("grade",)
    search_fields = ("student__student_code","subject__code")
