from django.contrib import admin
from .models import Student, Teacher

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('enrollment_no', 'name', 'course', 'semester', 'email', 'mobile')
    search_fields = ('enrollment_no', 'name', 'email')
    list_filter = ('course', 'semester')

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('teacher_id', 'name', 'department', 'email', 'mobile')
    search_fields = ('teacher_id', 'name', 'email')
    list_filter = ('department',)
