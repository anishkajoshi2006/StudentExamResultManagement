from django import forms
from .models import Subject, Exam

class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['subject_code', 'subject_name']
        widgets = {
            'subject_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., CS101'}),
            'subject_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Computer Networks'}),
        }


class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = ['exam_name', 'subject', 'exam_date', 'max_marks']
        widgets = {
            'exam_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Mid-Term Examination'}),
            'subject': forms.Select(attrs={'class': 'form-select'}),
            'exam_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'max_marks': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 100'}),
        }
