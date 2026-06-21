from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from rest_framework import viewsets, permissions

from .models import Subject, Exam
from .forms import SubjectForm, ExamForm
from .serializers import SubjectSerializer, ExamSerializer

# Subject Views
@login_required
@user_passes_test(lambda u: u.is_staff)
def subject_list(request):
    subjects = Subject.objects.all().order_by('subject_code')
    return render(request, 'manage_subjects.html', {'subjects': subjects})

@login_required
@user_passes_test(lambda u: u.is_staff)
def subject_create(request):
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Subject created successfully.")
            return redirect('manage_subjects')
    else:
        form = SubjectForm()
    return render(request, 'subject_form.html', {'form': form, 'title': 'Add Subject'})

@login_required
@user_passes_test(lambda u: u.is_staff)
def subject_update(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            form.save()
            messages.success(request, "Subject updated successfully.")
            return redirect('manage_subjects')
    else:
        form = SubjectForm(instance=subject)
    return render(request, 'subject_form.html', {'form': form, 'title': 'Edit Subject'})

@login_required
@user_passes_test(lambda u: u.is_staff)
def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        name = subject.subject_name
        subject.delete()
        messages.success(request, f"Subject {name} deleted successfully.")
        return redirect('manage_subjects')
    return render(request, 'confirm_delete.html', {
        'object': f"Subject {subject.subject_name} ({subject.subject_code})",
        'cancel_url': 'manage_subjects'
    })

# Exam Views
@login_required
@user_passes_test(lambda u: u.is_staff)
def exam_list(request):
    exams = Exam.objects.select_related('subject').all().order_by('exam_date')
    return render(request, 'manage_exams.html', {'exams': exams})

@login_required
@user_passes_test(lambda u: u.is_staff)
def exam_create(request):
    if request.method == 'POST':
        form = ExamForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Exam scheduled successfully.")
            return redirect('manage_exams')
    else:
        form = ExamForm()
    return render(request, 'exam_form.html', {'form': form, 'title': 'Schedule Exam'})

@login_required
@user_passes_test(lambda u: u.is_staff)
def exam_update(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    if request.method == 'POST':
        form = ExamForm(request.POST, instance=exam)
        if form.is_valid():
            form.save()
            messages.success(request, "Exam updated successfully.")
            return redirect('manage_exams')
    else:
        form = ExamForm(instance=exam)
    return render(request, 'exam_form.html', {'form': form, 'title': 'Edit Exam'})

@login_required
@user_passes_test(lambda u: u.is_staff)
def exam_delete(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    if request.method == 'POST':
        name = exam.exam_name
        exam.delete()
        messages.success(request, f"Exam {name} deleted successfully.")
        return redirect('manage_exams')
    return render(request, 'confirm_delete.html', {
        'object': f"Exam {exam.exam_name} ({exam.subject.subject_name})",
        'cancel_url': 'manage_exams'
    })

# DRF ViewSets
class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    permission_classes = [permissions.IsAuthenticated]

class ExamViewSet(viewsets.ModelViewSet):
    queryset = Exam.objects.all()
    serializer_class = ExamSerializer
    permission_classes = [permissions.IsAuthenticated]
