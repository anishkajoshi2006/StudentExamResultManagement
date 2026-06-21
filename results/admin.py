from django.contrib import admin
from .models import Result

@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'exam', 'subject', 'marks_obtained', 'percentage', 'grade', 'status', 'is_published')
    list_filter = ('status', 'is_published', 'exam', 'subject')
    search_fields = ('student__name', 'student__enrollment_no', 'exam__exam_name')
    readonly_fields = ('percentage', 'grade', 'status')
