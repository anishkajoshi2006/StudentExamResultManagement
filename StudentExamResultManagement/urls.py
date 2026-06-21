"""
URL configuration for StudentExamResultManagement project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework import routers

from results.views import (
    home_view, public_result_search, login_view, logout_view, dashboard,
    admin_dashboard, student_dashboard, teacher_dashboard, enter_marks,
    manage_results, edit_result, delete_result, publish_results,
    download_marksheet_pdf, ResultViewSet
)
from Student.views import (
    student_list, student_create, student_update, student_delete,
    student_profile_view, exam_schedule_view, StudentViewSet,
    teacher_list, teacher_create, teacher_update, teacher_delete, TeacherViewSet
)
from exams.views import (
    subject_list, subject_create, subject_update, subject_delete,
    exam_list, exam_create, exam_update, exam_delete,
    SubjectViewSet, ExamViewSet
)

# REST Framework Router
router = routers.DefaultRouter()
router.register(r'students', StudentViewSet, basename='api-students')
router.register(r'teachers', TeacherViewSet, basename='api-teachers')
router.register(r'subjects', SubjectViewSet, basename='api-subjects')
router.register(r'exams', ExamViewSet, basename='api-exams')
router.register(r'results', ResultViewSet, basename='api-results')

urlpatterns = [
    # Core Admin Panel (default Django)
    path('admin/', admin.site.urls),

    # Authentication
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),

    # Homepage & Dashboards
    path('', home_view, name='home'),
    path('public-search/', public_result_search, name='public_result_search'),
    path('dashboard/', dashboard, name='dashboard'),
    path('admin-dashboard/', admin_dashboard, name='admin_dashboard'),
    path('teacher-dashboard/', teacher_dashboard, name='teacher_dashboard'),
    path('student-dashboard/', student_dashboard, name='student_dashboard'),

    # Teacher Management CRUD (Admin Only)
    path('teachers/', teacher_list, name='manage_teachers'),
    path('teachers/add/', teacher_create, name='teacher_add'),
    path('teachers/<int:pk>/edit/', teacher_update, name='teacher_edit'),
    path('teachers/<int:pk>/delete/', teacher_delete, name='teacher_delete'),

    # Student Management CRUD (Admin Only)
    path('students/', student_list, name='manage_students'),
    path('students/add/', student_create, name='student_add'),
    path('students/<int:pk>/edit/', student_update, name='student_edit'),
    path('students/<int:pk>/delete/', student_delete, name='student_delete'),

    # Subject Management CRUD (Admin Only)
    path('subjects/', subject_list, name='manage_subjects'),
    path('subjects/add/', subject_create, name='subject_add'),
    path('subjects/<int:pk>/edit/', subject_update, name='subject_edit'),
    path('subjects/<int:pk>/delete/', subject_delete, name='subject_delete'),

    # Exam Management CRUD (Admin Only)
    path('exams/', exam_list, name='manage_exams'),
    path('exams/add/', exam_create, name='exam_add'),
    path('exams/<int:pk>/edit/', exam_update, name='exam_edit'),
    path('exams/<int:pk>/delete/', exam_delete, name='exam_delete'),

    # Results & Marks Entry CRUD (Admin Only)
    path('results/', manage_results, name='manage_results'),
    path('results/enter/', enter_marks, name='enter_marks'),
    path('results/<int:pk>/edit/', edit_result, name='edit_result'),
    path('results/<int:pk>/delete/', delete_result, name='delete_result'),
    path('results/publish/', publish_results, name='publish_results'),

    # Student Views
    path('profile/', student_profile_view, name='student_profile'),
    path('schedule/', exam_schedule_view, name='exam_schedule'),
    path('marksheet/<int:student_id>/pdf/', download_marksheet_pdf, name='download_marksheet_pdf'),

    # REST APIs
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls', namespace='rest_framework')),
]
