from django.contrib import admin
from .models import Subject, Exam

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('subject_code', 'subject_name')
    search_fields = ('subject_code', 'subject_name')

@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ('exam_name', 'subject', 'exam_date', 'max_marks')
    list_filter = ('subject', 'exam_date')
    search_fields = ('exam_name',)
