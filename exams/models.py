from django.db import models

class Subject(models.Model):
    subject_code = models.CharField(max_length=20, unique=True)
    subject_name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.subject_name} ({self.subject_code})"


class Exam(models.Model):
    exam_name = models.CharField(max_length=100)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='exams')
    exam_date = models.DateField()
    max_marks = models.IntegerField(default=100)

    def __str__(self):
        return f"{self.exam_name} - {self.subject.subject_name}"
    