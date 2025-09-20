from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.conf import settings
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import user_passes_test
from django.utils.decorators import method_decorator
from django.db.models import Q, Count

from .models import Student, Subject, Registration
from .forms import StudentSelectForm, SubjectSearchForm, AdminLoginForm, GradeForm
from .services import register_student_to_subject, RegistrationError

def home(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("grade_list")
    if request.session.get("student_id"):
        return redirect("student_profile")
    return render(request, "home.html")

# ---------------- Helper ----------------
def _get_current_student(request):
    sid = request.session.get("student_id")
    if not sid:
        return None
    try:
        return Student.objects.get(id=sid)
    except Student.DoesNotExist:
        return None

# ---------------- Auth แบบง่าย: เลือกนักเรียน ----------------
def select_student(request):
    form = StudentSelectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        if request.user.is_authenticated:
            auth_logout(request)               # <-- ล็อกเอาต์แอดมินถ้ามี
        request.session["student_id"] = form.cleaned_data["student"].id
        messages.success(request, "เลือกนักเรียนเรียบร้อย")
        return redirect("student_profile")
    return render(request, "select_student.html", {"form": form})

# ---------------- โปรไฟล์นักเรียน ----------------
def student_profile(request):
    student = _get_current_student(request)
    if not student:
        messages.info(request, "กรุณาเลือกนักเรียนก่อน")
        return redirect("select_student")
    regs = Registration.objects.select_related("subject").filter(student=student)
    return render(request, "student_profile.html", {"student": student, "regs": regs})

# ------------------------- logout นักเรียน -------------------------
from django.contrib import messages

def student_logout(request):
    request.session.pop("student_id", None)  # ลบ session นักเรียน
    messages.info(request, "ออกจากระบบนักเรียนแล้ว")
    return redirect("select_student")        # กลับไปหน้าเลือกนักเรียน

# ---------------- รายวิชาสำหรับลงทะเบียน ----------------
def subjects_list(request):
    student = _get_current_student(request)
    if not student:
        messages.info(request, "กรุณาเลือกนักเรียนก่อน")
        return redirect("select_student")

    form = SubjectSearchForm(request.GET or None)

    # เพิ่ม select_related('teacher') และนับ current_count ไว้ที่ฝั่ง view
    qs = Subject.objects.all().select_related('teacher').annotate(current_count=Count("registrations"))

    if form.is_valid() and form.cleaned_data.get("q"):
        q = form.cleaned_data["q"]
        qs = qs.filter(
            Q(name__icontains=q) |
            Q(code__icontains=q) |
            Q(teacher_name__icontains=q) |      # รองรับข้อมูลเก่า
            Q(teacher__name__icontains=q)       # รองรับตาราง Teacher ใหม่
        )

    enrolled_ids = Registration.objects.filter(student=student).values_list("subject_id", flat=True)
    qs = qs.exclude(id__in=enrolled_ids).order_by("code")

    page = Paginator(qs, 10).get_page(request.GET.get("page"))
    return render(request, "subjects_list.html", {"student": student, "page": page, "form": form})

# ---------------- รายละเอียดวิชา ----------------
def subject_detail(request, pk: int):
    student = _get_current_student(request)
    if not student:
        messages.info(request, "กรุณาเลือกนักเรียนก่อน")
        return redirect("select_student")
    subj = get_object_or_404(Subject, pk=pk)
    current = subj.registrations.count()  # นับใน view แล้วส่งค่าไปให้ template แสดง
    return render(request, "subject_detail.html", {"student": student, "subj": subj, "current": current})

# ---------------- ลงทะเบียน ----------------
def register_subject(request, pk: int):
    student = _get_current_student(request)
    if not student:
        messages.info(request, "กรุณาเลือกนักเรียนก่อน")
        return redirect("select_student")
    subj = get_object_or_404(Subject, pk=pk)

    if request.method != "POST":
        messages.error(request, "วิธีการเรียกไม่ถูกต้อง")
        return redirect("subjects_list")

    try:
        register_student_to_subject(student, subj)
    except RegistrationError as e:
        messages.error(request, str(e))
        return redirect("subject_detail", pk=subj.id)

    messages.success(request, f"ลงทะเบียนวิชา {subj.code} - {subj.name} สำเร็จ")
    return redirect("student_profile")


# ---------------- admin ----------------

def _is_admin(request):
    return request.user.is_authenticated and request.user.is_staff

def admin_login(request):
    if _is_admin(request):
        return redirect("grade_list")
    form = AdminLoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        u = authenticate(request,
                         username=form.cleaned_data["username"],
                         password=form.cleaned_data["password"])
        if u and u.is_staff:
            auth_login(request, u)
            # ล้างสถานะนักเรียนออก เพื่อไม่ให้บทบาทซ้อนกัน
            request.session.pop("student_id", None)
            messages.success(request, "เข้าสู่ระบบแอดมินสำเร็จ")
            return redirect("grade_list")
        messages.error(request, "ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง หรือไม่มีสิทธิ์แอดมิน")
    return render(request, "admin_login.html", {"form": form})

def admin_logout(request):
    auth_logout(request)
    messages.info(request, "ออกจากระบบแอดมินแล้ว")
    return redirect("admin_login")

# ตรวจสิทธิ์ด้วย decorator (ถ้าไม่ผ่านจะ redirect ไป admin_login)
admin_required = user_passes_test(lambda u: u.is_authenticated and u.is_staff, login_url="admin_login")

@admin_required
def grade_list(request):
    q = request.GET.get("q","")
    g = request.GET.get("grade","")
    regs = Registration.objects.select_related("student","subject").order_by("student__student_code","subject__code")
    if q:
        regs = regs.filter(
            Q(student__student_code__icontains=q) |
            Q(student__first_name__icontains=q) |
            Q(student__last_name__icontains=q) |
            Q(subject__code__icontains=q) |
            Q(subject__name__icontains=q)
        )
    if g:
        regs = regs.filter(grade=g)
    return render(request, "grade_list.html", {"regs": regs, "q": q, "g": g})

@admin_required
def grade_edit(request, reg_id: int):
    reg = get_object_or_404(Registration.objects.select_related("student", "subject"), id=reg_id)
    form = GradeForm(request.POST or None, instance=reg)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "บันทึกเกรดเรียบร้อย")
        return redirect("grade_list")
    return render(request, "grade_form.html", {"form": form, "reg": reg})


