from django.urls import path
from . import views as v

urlpatterns = [
    path('', v.home, name='home'),
    path('student-login/', v.select_student, name='select_student'),  # <— เปลี่ยนจาก '' เป็น path แยก
    path('me/', v.student_profile, name='student_profile'),
    path('student-logout/', v.student_logout, name='student_logout'),
    path('subjects/', v.subjects_list, name='subjects_list'),
    path('subjects/<int:pk>/', v.subject_detail, name='subject_detail'),
    path('subjects/<int:pk>/register/', v.register_subject, name='register_subject'),
    path('admin-login/', v.admin_login, name='admin_login'),
    path('admin-logout/', v.admin_logout, name='admin_logout'),
    path('grades/', v.grade_list, name='grade_list'),
    path('grades/<int:reg_id>/', v.grade_edit, name='grade_edit'),
]
