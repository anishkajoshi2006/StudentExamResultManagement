from django import forms
from django.contrib.auth.models import User
from .models import Student, Teacher

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['enrollment_no', 'name', 'father_name', 'email', 'mobile', 'course', 'semester']
        widgets = {
            'enrollment_no': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Enrollment Number'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Student Name'}),
            'father_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Father\'s Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter Email Address'}),
            'mobile': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Mobile Number'}),
            'course': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Course (e.g., B.Tech)'}),
            'semester': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Semester (1-8)'}),
        }

    def save(self, commit=True):
        student = super().save(commit=False)
        
        enrollment_no = self.cleaned_data['enrollment_no']
        email = self.cleaned_data['email']
        name = self.cleaned_data['name']
        
        # Split name into first and last name
        names = name.split(' ', 1)
        first_name = names[0]
        last_name = names[1] if len(names) > 1 else ''

        if hasattr(student, 'user') and student.user:
            # Update existing user
            user = student.user
            user.email = email
            user.first_name = first_name
            user.last_name = last_name
            if commit:
                user.save()
        else:
            # Create a new Django User
            # First see if a user with this enrollment_no already exists
            user, created = User.objects.get_or_create(username=enrollment_no)
            if created:
                user.set_password(enrollment_no)
            user.email = email
            user.first_name = first_name
            user.last_name = last_name
            user.save()
            student.user = user

        if commit:
            student.save()
        return student


class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = ['teacher_id', 'name', 'email', 'mobile', 'department']
        widgets = {
            'teacher_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Teacher ID'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Teacher Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter Email Address'}),
            'mobile': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Mobile Number'}),
            'department': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Department (e.g., CSE)'}),
        }

    def save(self, commit=True):
        teacher = super().save(commit=False)
        
        teacher_id = self.cleaned_data['teacher_id']
        email = self.cleaned_data['email']
        name = self.cleaned_data['name']
        
        # Split name into first and last name
        names = name.split(' ', 1)
        first_name = names[0]
        last_name = names[1] if len(names) > 1 else ''

        if hasattr(teacher, 'user') and teacher.user:
            # Update existing user
            user = teacher.user
            user.email = email
            user.first_name = first_name
            user.last_name = last_name
            if commit:
                user.save()
        else:
            # Create a new Django User
            user, created = User.objects.get_or_create(username=teacher_id)
            if created:
                user.set_password(teacher_id)
            user.email = email
            user.first_name = first_name
            user.last_name = last_name
            user.save()
            teacher.user = user

        if commit:
            teacher.save()
        return teacher
