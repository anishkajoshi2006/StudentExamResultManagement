from rest_framework import serializers
from .models import Student, Teacher

class StudentSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Student
        fields = ['id', 'username', 'enrollment_no', 'name', 'father_name', 'email', 'mobile', 'course', 'semester']


class TeacherSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Teacher
        fields = ['id', 'username', 'teacher_id', 'name', 'email', 'mobile', 'department']
