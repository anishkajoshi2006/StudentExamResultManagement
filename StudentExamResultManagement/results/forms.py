from django import forms
from .models import Result

class ResultForm(forms.ModelForm):
    class Meta:
        model = Result
        fields = ['student', 'exam', 'marks_obtained', 'is_published']
        widgets = {
            'student': forms.Select(attrs={'class': 'form-select'}),
            'exam': forms.Select(attrs={'class': 'form-select'}),
            'marks_obtained': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 85'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        exam = cleaned_data.get('exam')
        marks_obtained = cleaned_data.get('marks_obtained')

        if exam and marks_obtained is not None:
            if marks_obtained > exam.max_marks:
                self.add_error('marks_obtained', f"Marks obtained ({marks_obtained}) cannot exceed maximum marks ({exam.max_marks}) for this exam.")
            if marks_obtained < 0:
                self.add_error('marks_obtained', "Marks obtained cannot be negative.")
        return cleaned_data
