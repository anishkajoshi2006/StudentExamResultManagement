from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login as auth_login, logout as auth_logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count, Avg, Q
from django.http import HttpResponse, HttpResponseForbidden, JsonResponse
from rest_framework import viewsets, permissions

from Student.models import Student, Teacher
from exams.models import Subject, Exam
from .models import Result
from .forms import ResultForm
from .serializers import ResultSerializer

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# Public Landing Homepage View
def home_view(request):
    total_students = Student.objects.count()
    total_courses = Subject.objects.count()
    total_faculties = Teacher.objects.values('department').distinct().count() or 4
    total_exams = Exam.objects.count()
    
    context = {
        'total_students': total_students,
        'total_courses': total_courses,
        'total_faculties': total_faculties,
        'total_exams': total_exams,
    }
    return render(request, 'home.html', context)

# Public AJAX Result Search View
def public_result_search(request):
    enrollment_no = request.GET.get('enrollment_no', '').strip()
    if not enrollment_no:
        return JsonResponse({'error': 'Please enter a valid enrollment number.'}, status=400)
    
    student = Student.objects.filter(enrollment_no=enrollment_no).first()
    if not student:
        return JsonResponse({'error': 'No student found with this enrollment number.'}, status=404)
        
    results = Result.objects.filter(student=student, is_published=True).select_related('exam', 'subject')
    if not results.exists():
        return JsonResponse({'error': 'No published examination results found for this student.'}, status=404)
        
    results_list = []
    total_max = 0
    total_obtained = 0
    for r in results:
        results_list.append({
            'subject_code': r.subject.subject_code,
            'subject_name': r.subject.subject_name,
            'exam_name': r.exam.exam_name,
            'max_marks': r.exam.max_marks,
            'marks_obtained': r.marks_obtained,
            'percentage': float(r.percentage),
            'grade': r.grade,
            'status': r.status,
        })
        total_max += r.exam.max_marks
        total_obtained += r.marks_obtained
        
    overall_percentage = round((total_obtained / total_max * 100), 2) if total_max > 0 else 0
    
    pct = overall_percentage
    if pct >= 90:
        overall_grade = 'A+'
    elif pct >= 80:
        overall_grade = 'A'
    elif pct >= 70:
        overall_grade = 'B'
    elif pct >= 60:
        overall_grade = 'C'
    elif pct >= 50:
        overall_grade = 'D'
    elif pct >= 40:
        overall_grade = 'E'
    else:
        overall_grade = 'F'
        
    overall_status = 'Pass' if pct >= 40 else 'Fail'

    return JsonResponse({
        'student_name': student.name,
        'enrollment_no': student.enrollment_no,
        'course': student.course,
        'semester': student.semester,
        'results': results_list,
        'overall_percentage': overall_percentage,
        'overall_grade': overall_grade,
        'overall_status': overall_status,
        'total_max': total_max,
        'total_obtained': total_obtained,
    })

# Unified Login View
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)
        if user is not None:
            auth_login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, 'login.html')

def logout_view(request):
    auth_logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')

# Role Helpers
def is_admin(user):
    return user.is_authenticated and (user.is_superuser or (user.is_staff and not hasattr(user, 'teacher_profile')))

def is_teacher(user):
    return user.is_authenticated and hasattr(user, 'teacher_profile')

def is_admin_or_teacher(user):
    return user.is_authenticated and (user.is_superuser or user.is_staff or hasattr(user, 'teacher_profile'))

# Dashboard routing
@login_required
def dashboard(request):
    if hasattr(request.user, 'teacher_profile'):
        return redirect('teacher_dashboard')
    elif hasattr(request.user, 'student_profile'):
        return redirect('student_dashboard')
    elif request.user.is_staff or request.user.is_superuser:
        return redirect('admin_dashboard')
    else:
        auth_logout(request)
        messages.error(request, "Account is not configured correctly. Contact administrator.")
        return redirect('login')

# Admin Dashboard
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    total_students = Student.objects.count()
    total_subjects = Subject.objects.count()
    total_exams = Exam.objects.count()
    total_results = Result.objects.count()
    
    pass_count = Result.objects.filter(status='Pass').count()
    fail_count = Result.objects.filter(status='Fail').count()
    
    avg_percentage = Result.objects.aggregate(avg_pct=Avg('percentage'))['avg_pct'] or 0
    avg_percentage = round(avg_percentage, 2)
    
    recent_results = Result.objects.select_related('student', 'exam', 'subject').order_by('-id')[:5]
    
    subject_stats = Result.objects.values('subject__subject_name').annotate(avg_pct=Avg('percentage')).order_by('-avg_pct')
    
    context = {
        'total_students': total_students,
        'total_subjects': total_subjects,
        'total_exams': total_exams,
        'total_results': total_results,
        'pass_count': pass_count,
        'fail_count': fail_count,
        'avg_percentage': avg_percentage,
        'recent_results': recent_results,
        'subject_stats': subject_stats,
    }
    return render(request, 'admin_dashboard.html', context)

# Teacher Dashboard
@login_required
@user_passes_test(is_teacher)
def teacher_dashboard(request):
    teacher = request.user.teacher_profile
    total_students = Student.objects.count()
    total_subjects = Subject.objects.count()
    total_exams = Exam.objects.count()
    
    recent_results = Result.objects.select_related('student', 'exam', 'subject').order_by('-id')[:5]
    
    context = {
        'teacher': teacher,
        'total_students': total_students,
        'total_subjects': total_subjects,
        'total_exams': total_exams,
        'recent_results': recent_results,
    }
    return render(request, 'teacher_dashboard.html', context)

# Student Dashboard
@login_required
def student_dashboard(request):
    student = getattr(request.user, 'student_profile', None)
    if not student:
        return render(request, 'student_dashboard.html', {'error': 'No student profile linked to this user.'})
    
    results = Result.objects.filter(student=student, is_published=True).select_related('exam', 'subject')
    
    total_max = 0
    total_obtained = 0
    for r in results:
        total_max += r.exam.max_marks
        total_obtained += r.marks_obtained
    
    overall_percentage = round((total_obtained / total_max * 100), 2) if total_max > 0 else 0
    
    pct = overall_percentage
    if pct >= 90:
        overall_grade = 'A+'
    elif pct >= 80:
        overall_grade = 'A'
    elif pct >= 70:
        overall_grade = 'B'
    elif pct >= 60:
        overall_grade = 'C'
    elif pct >= 50:
        overall_grade = 'D'
    elif pct >= 40:
        overall_grade = 'E'
    else:
        overall_grade = 'F'
        
    overall_status = 'Pass' if pct >= 40 else 'Fail' if total_max > 0 else 'N/A'
    
    all_exams = Exam.objects.select_related('subject').order_by('exam_date')
    
    context = {
        'student': student,
        'results': results,
        'total_max': total_max,
        'total_obtained': total_obtained,
        'overall_percentage': overall_percentage,
        'overall_grade': overall_grade,
        'overall_status': overall_status,
        'all_exams': all_exams,
    }
    return render(request, 'student_dashboard.html', context)

# Enter Marks (View & Create Result)
@login_required
@user_passes_test(is_admin_or_teacher)
def enter_marks(request):
    if request.method == 'POST':
        form = ResultForm(request.POST)
        if form.is_valid():
            student = form.cleaned_data['student']
            exam = form.cleaned_data['exam']
            marks_obtained = form.cleaned_data['marks_obtained']
            is_published = form.cleaned_data['is_published']
            
            result_obj, created = Result.objects.get_or_create(
                student=student, 
                exam=exam,
                defaults={'marks_obtained': marks_obtained, 'is_published': is_published}
            )
            if not created:
                result_obj.marks_obtained = marks_obtained
                result_obj.is_published = is_published
                result_obj.save()
                messages.success(request, f"Updated marks for {student.name} in {exam.exam_name}.")
            else:
                messages.success(request, f"Entered marks for {student.name} in {exam.exam_name}.")
            return redirect('manage_results')
    else:
        form = ResultForm()
    
    context = {
        'form': form,
        'title': 'Enter Marks',
    }
    return render(request, 'enter_marks.html', context)

# Manage Results
@login_required
@user_passes_test(is_admin_or_teacher)
def manage_results(request):
    results = Result.objects.select_related('student', 'exam', 'subject').order_by('-id')
    return render(request, 'manage_results.html', {'results': results})

# Edit Result Marks
@login_required
@user_passes_test(is_admin_or_teacher)
def edit_result(request, pk):
    result = get_object_or_404(Result, pk=pk)
    if request.method == 'POST':
        form = ResultForm(request.POST, instance=result)
        if form.is_valid():
            form.save()
            messages.success(request, f"Updated marks for {result.student.name} in {result.exam.exam_name}.")
            return redirect('manage_results')
    else:
        form = ResultForm(instance=result)
        
    context = {
        'form': form,
        'title': 'Edit Marks',
    }
    return render(request, 'enter_marks.html', context)

# Delete Result Marks
@login_required
@user_passes_test(is_admin_or_teacher)
def delete_result(request, pk):
    result = get_object_or_404(Result, pk=pk)
    if request.method == 'POST':
        name = result.student.name
        exam = result.exam.exam_name
        result.delete()
        messages.success(request, f"Deleted marks of {name} for {exam}.")
        return redirect('manage_results')
    return render(request, 'confirm_delete.html', {
        'object': f"Marks of {result.student.name} for {result.exam.exam_name}",
        'cancel_url': 'manage_results'
    })

# Publish Results View (bulk toggle)
@login_required
@user_passes_test(is_admin)
def publish_results(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        exam_id = request.POST.get('exam_id')
        
        if exam_id:
            if action == 'publish':
                Result.objects.filter(exam_id=exam_id).update(is_published=True)
                messages.success(request, "All results for the selected exam have been published.")
            elif action == 'unpublish':
                Result.objects.filter(exam_id=exam_id).update(is_published=False)
                messages.success(request, "All results for the selected exam have been unpublished.")
        else:
            if action == 'publish_all':
                Result.objects.all().update(is_published=True)
                messages.success(request, "All examination results have been published.")
            elif action == 'unpublish_all':
                Result.objects.all().update(is_published=False)
                messages.success(request, "All examination results have been unpublished.")
        return redirect('publish_results')
        
    exams = Exam.objects.annotate(
        total_results=Count('results'),
        published_results=Count('results', filter=Q(results__is_published=True))
    )
    return render(request, 'publish_results.html', {'exams': exams})

# PDF Marksheet Download view using reportlab
@login_required
def download_marksheet_pdf(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    
    # Security check: only staff or the student themselves can download
    if not request.user.is_staff:
        if not hasattr(request.user, 'student_profile') or request.user.student_profile.id != student.id:
            return HttpResponseForbidden("You are not authorized to download this marksheet.")

    results = Result.objects.filter(student=student, is_published=True).select_related('exam', 'subject')
    if not results.exists():
        return HttpResponse("No published results available for this student to generate marksheet.", status=404)

    # Setup document
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Marksheet_{student.enrollment_no}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    story = []

    # Custom styling
    styles = getSampleStyleSheet()
    primary_color = colors.HexColor("#1A365D")
    secondary_color = colors.HexColor("#2B6CB0")
    border_color = colors.HexColor("#CBD5E0")
    light_bg = colors.HexColor("#F7FAFC")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        textColor=primary_color,
        spaceAfter=5,
        alignment=1
    )
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        textColor=secondary_color,
        spaceAfter=20,
        alignment=1
    )

    story.append(Paragraph("STUDENT EXAMINATION REPORT CARD", title_style))
    story.append(Paragraph("Official Academic Transcript & Marksheet", subtitle_style))
    story.append(Spacer(1, 10))

    # Student Info Table
    info_data = [
        [Paragraph("<b>Enrollment No:</b>", styles['Normal']), Paragraph(student.enrollment_no, styles['Normal']),
         Paragraph("<b>Student Name:</b>", styles['Normal']), Paragraph(student.name, styles['Normal'])],
        [Paragraph("<b>Father's Name:</b>", styles['Normal']), Paragraph(student.father_name, styles['Normal']),
         Paragraph("<b>Course:</b>", styles['Normal']), Paragraph(student.course, styles['Normal'])],
        [Paragraph("<b>Semester:</b>", styles['Normal']), Paragraph(f"Semester {student.semester}", styles['Normal']),
         Paragraph("<b>Email ID:</b>", styles['Normal']), Paragraph(student.email, styles['Normal'])]
    ]
    info_table = Table(info_data, colWidths=[100, 165, 95, 170])
    info_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('LINEBELOW', (0,0), (-1,-1), 0.5, border_color),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 20))

    # Grades details table
    story.append(Paragraph("<b>Academic Subject Grades</b>", ParagraphStyle('SubHeader', parent=styles['Heading2'], textColor=primary_color, fontSize=13, spaceAfter=8)))
    
    results_data = [
        ["Subject Code", "Subject Name", "Exam Name", "Max Marks", "Marks Obtained", "Percentage", "Grade", "Status"]
    ]
    
    total_max = 0
    total_obtained = 0
    
    for r in results:
        results_data.append([
            r.subject.subject_code,
            r.subject.subject_name,
            r.exam.exam_name,
            str(r.exam.max_marks),
            str(r.marks_obtained),
            f"{r.percentage}%",
            r.grade,
            r.status
        ])
        total_max += r.exam.max_marks
        total_obtained += r.marks_obtained

    overall_percentage = round((total_obtained / total_max * 100), 2) if total_max > 0 else 0
    
    if overall_percentage >= 90:
        overall_grade = 'A+'
    elif overall_percentage >= 80:
        overall_grade = 'A'
    elif overall_percentage >= 70:
        overall_grade = 'B'
    elif overall_percentage >= 60:
        overall_grade = 'C'
    elif overall_percentage >= 50:
        overall_grade = 'D'
    elif overall_percentage >= 40:
        overall_grade = 'E'
    else:
        overall_grade = 'F'
        
    overall_status = 'Pass' if overall_percentage >= 40 else 'Fail'

    # Widths sum to 530 (matches Letter width 612 - margins 80)
    results_table = Table(results_data, colWidths=[70, 120, 95, 55, 65, 60, 40, 25])
    
    table_styles = [
        ('BACKGROUND', (0,0), (-1,0), primary_color),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('ALIGN', (1,1), (1,-1), 'LEFT'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('GRID', (0,0), (-1,-1), 0.5, border_color),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]
    
    for i in range(1, len(results_data)):
        bg = light_bg if i % 2 == 0 else colors.white
        table_styles.append(('BACKGROUND', (0, i), (-1, i), bg))
        
        status_val = results_data[i][-1]
        text_col = colors.HexColor("#2F855A") if status_val == "Pass" else colors.HexColor("#C53030")
        table_styles.append(('TEXTCOLOR', (-1, i), (-1, i), text_col))
        table_styles.append(('FONTNAME', (-1, i), (-1, i), 'Helvetica-Bold'))

    results_table.setStyle(TableStyle(table_styles))
    story.append(results_table)
    story.append(Spacer(1, 20))

    # Summary box
    summary_data = [
        [Paragraph("<b>Total Maximum Marks:</b>", styles['Normal']), Paragraph(str(total_max), styles['Normal']),
         Paragraph("<b>Overall Percentage:</b>", styles['Normal']), Paragraph(f"{overall_percentage}%", styles['Normal'])],
        [Paragraph("<b>Total Marks Obtained:</b>", styles['Normal']), Paragraph(str(total_obtained), styles['Normal']),
         Paragraph("<b>Overall Grade & Status:</b>", styles['Normal']), Paragraph(f"{overall_grade} ({overall_status})", styles['Normal'])]
    ]
    summary_table = Table(summary_data, colWidths=[150, 100, 160, 120])
    summary_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('GRID', (0,0), (-1,-1), 1, primary_color),
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#EDF2F7")),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 40))

    # Signature Block
    sig_data = [
        ["", ""],
        ["_________________________", "_________________________"],
        ["Controller of Examinations", "Authorized Seal & Signature"]
    ]
    sig_table = Table(sig_data, colWidths=[265, 265])
    sig_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('FONTNAME', (0,2), (-1,2), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0,2), (-1,2), primary_color),
    ]))
    story.append(sig_table)

    doc.build(story)
    return response

# DRF Result ViewSet
class ResultViewSet(viewsets.ModelViewSet):
    queryset = Result.objects.all()
    serializer_class = ResultSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff or hasattr(user, 'teacher_profile'):
            return Result.objects.all()
        elif hasattr(user, 'student_profile'):
            return Result.objects.filter(student=user.student_profile, is_published=True)
        return Result.objects.none()