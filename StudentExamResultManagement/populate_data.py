import os
import django
import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'StudentExamResultManagement.settings')
django.setup()

from django.contrib.auth.models import User
from Student.models import Student, Teacher
from exams.models import Subject, Exam
from results.models import Result

def populate():
    print("Populating database...")
    
    # Clear existing data to avoid duplicates or stale data
    Result.objects.all().delete()
    Exam.objects.all().delete()
    Subject.objects.all().delete()
    Student.objects.all().delete()
    Teacher.objects.all().delete()
    User.objects.filter(is_superuser=False).delete()
    print("Cleared existing test records.")
    
    # 1. Create superuser
    admin_user = User.objects.filter(username='admin').first()
    if not admin_user:
        User.objects.create_superuser('admin', 'admin@example.com', 'admin')
        print("Superuser 'admin' created (password: admin)")
    else:
        admin_user.set_password('admin')
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.save()
        print("Superuser 'admin' password reset to 'admin'")
        
    # 2. Create Subjects
    sub_data = [
        ('CS101', 'Computer Programming'),
        ('CS102', 'Data Structures & Algorithms'),
        ('CS201', 'Database Management Systems'),
        ('CS202', 'Operating Systems'),
        ('CS301', 'Computer Networks'),
    ]
    subjects = []
    for code, name in sub_data:
        sub, created = Subject.objects.get_or_create(subject_code=code, defaults={'subject_name': name})
        subjects.append(sub)
        if created:
            print(f"Created Subject: {name} ({code})")
            
    # 3. Create Exams
    exam_data = [
        ('Mid-Term Examination', subjects[0], datetime.date(2026, 4, 15), 50),
        ('End-Semester Examination', subjects[0], datetime.date(2026, 6, 20), 100),
        ('Mid-Term Examination', subjects[1], datetime.date(2026, 4, 18), 50),
        ('End-Semester Examination', subjects[1], datetime.date(2026, 6, 22), 100),
        ('Mid-Term Examination', subjects[2], datetime.date(2026, 4, 20), 50),
        ('End-Semester Examination', subjects[2], datetime.date(2026, 6, 25), 100),
    ]
    exams = []
    for name, sub, date, max_m in exam_data:
        ex, created = Exam.objects.get_or_create(
            exam_name=name,
            subject=sub,
            defaults={'exam_date': date, 'max_marks': max_m}
        )
        exams.append(ex)
        if created:
            print(f"Created Exam: {name} for {sub.subject_name}")

    # 4. Create Students and their User accounts
    student_data = [
        ('EN202601', 'Anishka Joshi', 'Devendra Joshi', 'anishka@student.com', '9876543210', 'B.Tech CSE', 4),
        ('EN202602', 'Aditi Joshi', 'Om prakash Joshi', 'aditi@student.com', '9876543211', 'B.Tech CSE', 4),
        ('EN202603', 'Sanchita Khiyani', 'Sumit Khiyani', 'sanchita@student.com', '9876543212', 'B.Tech IT', 4),
        ('EN202604', 'Divyanshi Sen', 'Rajesh Sen', 'divyanshi@student.com', '9876543213', 'B.Tech CSE', 4),
        ('EN202605', 'Kareena Patidar', 'Suresh Patidar', 'kareena@student.com', '9876543214', 'B.Tech IT', 4),
    ]
    students = []
    for enroll, name, father, email, mobile, course, sem in student_data:
        user, created_u = User.objects.get_or_create(username=enroll)
        user.set_password(enroll)
        user.email = email
        names = name.split(' ', 1)
        user.first_name = names[0]
        user.last_name = names[1] if len(names) > 1 else ''
        user.save()
            
        student, created_s = Student.objects.get_or_create(
            enrollment_no=enroll,
            defaults={
                'user': user,
                'name': name,
                'father_name': father,
                'email': email,
                'mobile': mobile,
                'course': course,
                'semester': sem
            }
        )
        students.append(student)
        print(f"Created/Updated Student: {name} (Enrollment: {enroll})")

    # 4b. Create Teachers
    teacher_data = [
        ('T202601', 'Dr. Amit Sharma', 'amit@teacher.com', '9876543220', 'Computer Science & Engineering'),
        ('T202602', 'Prof. Priya Patel', 'priya@teacher.com', '9876543221', 'Information Technology'),
    ]
    for tid, name, email, mobile, dept in teacher_data:
        user, created_u = User.objects.get_or_create(username=tid)
        user.set_password(tid)
        user.email = email
        names = name.split(' ', 1)
        user.first_name = names[0]
        user.last_name = names[1] if len(names) > 1 else ''
        user.save()
        
        Teacher.objects.get_or_create(
            teacher_id=tid,
            defaults={
                'user': user,
                'name': name,
                'email': email,
                'mobile': mobile,
                'department': dept
            }
        )
        print(f"Created/Updated Teacher: {name} (ID: {tid})")

    # 5. Create Results
    res_data = [
        (students[0], exams[0], 42, True), # CS101 Mid-term (42/50)
        (students[0], exams[1], 88, True), # CS101 End-term (88/100)
        (students[0], exams[2], 38, True), # CS102 Mid-term (38/50)
        (students[0], exams[3], 82, True), # CS102 End-term (82/100)
        (students[0], exams[4], 45, False),# CS201 Mid-term (45/50) - Draft

        # Aditi Joshi results
        (students[1], exams[0], 35, True), 
        (students[1], exams[1], 72, True), 
        (students[1], exams[2], 22, True), 
        (students[1], exams[3], 55, True), 

        # Sanchita Khiyani results (Failing DSA)
        (students[2], exams[0], 40, True), 
        (students[2], exams[1], 78, True), 
        (students[2], exams[2], 12, True), 
        (students[2], exams[3], 35, True), 

        # Divyanshi Sen results
        (students[3], exams[0], 45, True),
        (students[3], exams[1], 92, True),
        
        # Kareena Patidar results
        (students[4], exams[0], 41, True),
        (students[4], exams[1], 84, True),
    ]
    
    for stud, exam, marks, pub in res_data:
        res, created = Result.objects.get_or_create(
            student=stud,
            exam=exam,
            defaults={'marks_obtained': marks, 'is_published': pub}
        )
        if created:
            print(f"Created Result for {stud.name} in {exam.exam_name}: {marks} marks (Published: {pub})")

    print("Database population completed successfully!")

if __name__ == '__main__':
    populate()
