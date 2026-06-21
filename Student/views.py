from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from rest_framework import viewsets, permissions

from .models import Student, Teacher
from .forms import StudentForm, TeacherForm
from .serializers import StudentSerializer, TeacherSerializer
from exams.models import Exam

# List Students (Admin only)
@login_required
@user_passes_test(lambda u: u.is_staff)
def student_list(request):
    students = Student.objects.all().order_by('enrollment_no')
    return render(request, 'manage_students.html', {'students': students})

# Create Student (Admin only)
@login_required
@user_passes_test(lambda u: u.is_staff)
def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Student profile and user account created successfully.")
            return redirect('manage_students')
    else:
        form = StudentForm()
    return render(request, 'student_form.html', {'form': form, 'title': 'Add Student'})

# Update Student (Admin only)
@login_required
@user_passes_test(lambda u: u.is_staff)
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Student profile updated successfully.")
            return redirect('manage_students')
    else:
        form = StudentForm(instance=student)
    return render(request, 'student_form.html', {'form': form, 'title': 'Edit Student'})

# Delete Student (Admin only)
@login_required
@user_passes_test(lambda u: u.is_staff)
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        user = student.user
        name = student.name
        student.delete()
        if user:
            user.delete()
        messages.success(request, f"Student {name} and their user account have been deleted.")
        return redirect('manage_students')
    return render(request, 'confirm_delete.html', {
        'object': f"Student {student.name} ({student.enrollment_no})",
        'cancel_url': 'manage_students'
    })

# Student Profile View
@login_required
def student_profile_view(request):
    student = getattr(request.user, 'student_profile', None)
    if not student:
        if request.user.is_staff:
            return redirect('manage_students')
        return render(request, 'student_profile.html', {'error': 'No student profile linked.'})
    return render(request, 'student_profile.html', {'student': student})

# Exam Schedule View
@login_required
def exam_schedule_view(request):
    student = getattr(request.user, 'student_profile', None)
    if student:
        # Filter exams relevant to student course/semester if desired, or show all
        exams = Exam.objects.filter(subject__exams__results__student=student).distinct()
        if not exams.exists():
            exams = Exam.objects.select_related('subject').order_by('exam_date')
    else:
        exams = Exam.objects.select_related('subject').order_by('exam_date')
    return render(request, 'exam_schedule.html', {'exams': exams})

# DRF Student ViewSet
class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Student.objects.all()
        elif hasattr(user, 'student_profile'):
            return Student.objects.filter(id=user.student_profile.id)
        return Student.objects.none()


# List Teachers (Admin only)
@login_required
@user_passes_test(lambda u: u.is_staff and not hasattr(u, 'teacher_profile'))
def teacher_list(request):
    teachers = Teacher.objects.all().order_by('teacher_id')
    return render(request, 'manage_teachers.html', {'teachers': teachers})


# Create Teacher (Admin only)
@login_required
@user_passes_test(lambda u: u.is_staff and not hasattr(u, 'teacher_profile'))
def teacher_create(request):
    if request.method == 'POST':
        form = TeacherForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Teacher profile and user account created successfully.")
            return redirect('manage_teachers')
    else:
        form = TeacherForm()
    return render(request, 'teacher_form.html', {'form': form, 'title': 'Add Teacher'})


# Update Teacher (Admin only)
@login_required
@user_passes_test(lambda u: u.is_staff and not hasattr(u, 'teacher_profile'))
def teacher_update(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        form = TeacherForm(request.POST, instance=teacher)
        if form.is_valid():
            form.save()
            messages.success(request, "Teacher profile updated successfully.")
            return redirect('manage_teachers')
    else:
        form = TeacherForm(instance=teacher)
    return render(request, 'teacher_form.html', {'form': form, 'title': 'Edit Teacher'})


# Delete Teacher (Admin only)
@login_required
@user_passes_test(lambda u: u.is_staff and not hasattr(u, 'teacher_profile'))
def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        user = teacher.user
        name = teacher.name
        teacher.delete()
        if user:
            user.delete()
        messages.success(request, f"Teacher {name} and their user account have been deleted.")
        return redirect('manage_teachers')
    return render(request, 'confirm_delete.html', {
        'object': f"Teacher {teacher.name} ({teacher.teacher_id})",
        'cancel_url': 'manage_teachers'
    })


# DRF Teacher ViewSet
class TeacherViewSet(viewsets.ModelViewSet):
    queryset = Teacher.objects.all()
    serializer_class = TeacherSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # Admins can see all, teachers can see themselves, students cannot see teachers
        if user.is_staff and not hasattr(user, 'teacher_profile'):
            return Teacher.objects.all()
        elif hasattr(user, 'teacher_profile'):
            return Teacher.objects.filter(id=user.teacher_profile.id)
        return Teacher.objects.none()
