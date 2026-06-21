from rest_framework import serializers
from .models import Subject, Exam

class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ['id', 'subject_code', 'subject_name']


class ExamSerializer(serializers.ModelSerializer):
    subject_details = SubjectSerializer(source='subject', read_only=True)

    class Meta:
        model = Exam
        fields = ['id', 'exam_name', 'subject', 'subject_details', 'exam_date', 'max_marks']
