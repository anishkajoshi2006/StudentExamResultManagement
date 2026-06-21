from rest_framework import serializers
from .models import Result
from Student.serializers import StudentSerializer
from exams.serializers import SubjectSerializer, ExamSerializer

class ResultSerializer(serializers.ModelSerializer):
    student_details = StudentSerializer(source='student', read_only=True)
    exam_details = ExamSerializer(source='exam', read_only=True)
    subject_details = SubjectSerializer(source='subject', read_only=True)

    class Meta:
        model = Result
        fields = [
            'id', 'student', 'student_details', 'exam', 'exam_details', 
            'subject', 'subject_details', 'marks_obtained', 'percentage', 
            'grade', 'status', 'is_published'
        ]
        read_only_fields = ['percentage', 'grade', 'status', 'subject']
