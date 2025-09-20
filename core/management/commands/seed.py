from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from datetime import date
from core.models import Student, Teacher, Subject, Registration

class Command(BaseCommand):
    help = "สร้างข้อมูลตัวอย่างรวดเร็วสำหรับการสอบ"

    def handle(self, *args, **kwargs):
        # --- Students (>=15 ปี) ---
        if Student.objects.count() == 0:
            for i in range(20):  # <-- เดิม 15 แก้เป็น 20 ให้ตรงข้อความ
                code = f"69{i:06d}"  # 69 + 6 หลัก = 8 หลัก
                title = "นาย" if i % 2 == 0 else "นางสาว"
                Student.objects.create(
                    student_code=code,
                    title=title,
                    first_name=f"ชื่อ{i}",
                    last_name="นามสกุล",
                    school="โรงเรียนสาธิต",
                    email=f"std{i}@example.com",
                    dob=date(2006, 1, 1),
                )
            self.stdout.write(self.style.SUCCESS("✔ สร้าง Student 20 รายการ"))

        # --- Teachers (A..J) ---
        teacher_names = ["ครู A","ครู B","ครู C","ครู D","ครู E","ครู F","ครู G","ครู H","ครู I","ครู J"]
        teachers = []
        for name in teacher_names:
            t, _ = Teacher.objects.get_or_create(
                name=name,
                defaults={"email": f"{name.split()[-1].lower()}@example.com"}
            )
            teachers.append(t)
        (tA, tB, tC, tD, tE, tF, tG, tH, tI, tJ) = teachers
        self.stdout.write(self.style.SUCCESS(f"✔ มี Teacher {len(teachers)} รายการ"))

        # --- Subjects: 20 วิชา, รหัส 0550xxxx, prereq = 3 วิชา ---
        # mapping: (code, name, credit, teacher, prereq_code, max_seats)
        subject_rows = [
            ("05500001", "คณิตพื้นฐาน",             3, tA, None,        5),
            ("05500002", "คณิตขั้นสูง",             3, tA, "05500001",  5),   # prereq 1
            ("05500003", "ฟิสิกส์พื้นฐาน",          3, tB, None,        -1),
            ("05500004", "เคมีพื้นฐาน",             3, tD, None,        10),
            ("05500005", "ชีววิทยาพื้นฐาน",        3, tC, None,        10),
            ("05500006", "ภาษาไทย",                 2, tC, None,        10),
            ("05500007", "สังคมศึกษา",              2, tC, None,        10),
            ("05500008", "คอมพิวเตอร์พื้นฐาน",      3, tF, None,        3),   # tF สอนวิชาเดียว
            ("05500009", "ประวัติศาสตร์",           2, tE, None,        10),
            ("05500010", "สุขศึกษา",                1, tH, None,        10),  # tH วิชาเดียว
            ("05500011", "ฟิสิกส์ขั้นสูง",           3, tB, "05500003",  5),   # prereq 2
            ("05500012", "เคมีขั้นสูง",              3, tD, "05500004",  5),   # prereq 3
            ("05500013", "คณิตเชิงคอมพิวเตอร์",     3, tA, None,        10),
            ("05500014", "ดาราศาสตร์",              2, tG, None,        10),  # tG วิชาเดียว
            ("05500015", "วิทยาการข้อมูลเบื้องต้น", 3, tJ, None,        10),  # tJ วิชาเดียว
            ("05500016", "เศรษฐศาสตร์เบื้องต้น",    2, tE, None,        10),
            ("05500017", "ภาษาอังกฤษ",               2, tC, None,        10),
            ("05500018", "ศิลปะ",                   2, tA, None,        10),
            ("05500019", "ดนตรี",                   2, tA, None,        10),
            ("05500020", "พลศึกษา",                 1, tI, None,        10),  # tI วิชาเดียว
        ]
        # หมายเหตุ: ถ้าอยากโชว์เคส "วิชาศึกษาทั่วไป" (ขึ้นต้น 9069) เปลี่ยนสัก 2 ตัว เช่น "90690001", "90690002" ก็ได้

        if Subject.objects.count() == 0:
            # สร้างใหม่ทั้งหมด
            for code, name, credit, teacher, prereq, max_seats in subject_rows:
                Subject.objects.create(
                    code=code, name=name, credit=credit,
                    teacher_name=teacher.name,   # เก็บชื่อผู้สอนเป็นข้อความ (ตรงสเปก)
                    teacher=teacher,             # และผูก FK (ตัวเลือกเพื่อความสมบูรณ์)
                    prereq_code=prereq,
                    max_seats=max_seats,
                )
            self.stdout.write(self.style.SUCCESS("✔ สร้าง Subject 20 รายการ (มี prereq 3 รายการ)"))
        else:
            # sync ข้อมูล (รองรับการรันซ้ำ)
            for code, name, credit, teacher, prereq, max_seats in subject_rows:
                s, _ = Subject.objects.get_or_create(code=code, defaults={
                    "name": name, "credit": credit,
                    "teacher_name": teacher.name, "teacher": teacher,
                    "prereq_code": prereq, "max_seats": max_seats,
                })
                changed = False
                if s.name != name: s.name = name; changed = True
                if s.credit != credit: s.credit = credit; changed = True
                if s.teacher != teacher: s.teacher = teacher; changed = True
                if s.teacher_name != teacher.name: s.teacher_name = teacher.name; changed = True
                if s.prereq_code != prereq: s.prereq_code = prereq; changed = True
                if s.max_seats != max_seats: s.max_seats = max_seats; changed = True
                if changed: s.save()

        # --- แอดมินในฐานข้อมูลจริง ---
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin123")
            self.stdout.write(self.style.SUCCESS("✔ สร้างผู้ใช้แอดมิน admin/admin123"))

        self.stdout.write(self.style.SUCCESS("เสร็จสิ้นการ seed ข้อมูลตัวอย่าง"))
