from django.db import models
from Student.models import Student
from exams.models import Subject, Exam

class Result(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='results')
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='results')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='results')
    marks_obtained = models.IntegerField()
    percentage = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    grade = models.CharField(max_length=2, blank=True)
    status = models.CharField(max_length=10, blank=True)
    is_published = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if self.exam_id and not self.subject_id:
            self.subject = self.exam.subject
        
        if self.exam and self.marks_obtained is not None:
            max_m = self.exam.max_marks if self.exam.max_marks > 0 else 100
            self.percentage = round((self.marks_obtained / max_m) * 100, 2)
            
            pct = self.percentage
            if pct >= 90:
                self.grade = 'A+'
            elif pct >= 80:
                self.grade = 'A'
            elif pct >= 70:
                self.grade = 'B'
            elif pct >= 60:
                self.grade = 'C'
            elif pct >= 50:
                self.grade = 'D'
            elif pct >= 40:
                self.grade = 'E'
            else:
                self.grade = 'F'
                
            if pct >= 40:
                self.status = 'Pass'
            else:
                self.status = 'Fail'
                
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student.name} - {self.exam.exam_name} ({self.marks_obtained})"
    