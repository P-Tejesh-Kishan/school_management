from django.db import models

class Teacher(models.Model):
    name = models.CharField(max_length=100)
    subject = models.CharField(max_length=50)
    email = models.EmailField()

    def __str__(self):
        return self.name


class Student(models.Model):
    name = models.CharField(max_length=100)
    roll_number = models.CharField(max_length=20, unique=True)
    maths = models.IntegerField()
    physics = models.IntegerField()
    chemistry = models.IntegerField()
    biology = models.IntegerField()
    english = models.IntegerField()

    def total_marks(self):
        return self.maths + self.physics + self.chemistry + self.biology + self.english

    def grade(self):
        total = self.total_marks()
        if total >= 450:
            return 'A+'
        elif total >= 400:
            return 'A'
        elif total >= 350:
            return 'B+'
        elif total >= 300:
            return 'B'
        else:
            return 'C'
    def get_percentage(self):
        return (self.total_marks() / 500) * 100

    def __str__(self):
        return f"{self.name} ({self.roll_number})"
class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=10, choices=[('Present', 'Present'), ('Absent', 'Absent')])

    class Meta:
        unique_together = ('student', 'date')  # Prevent duplicate attendance

    def __str__(self):
        return f"{self.student.name} - {self.date} - {self.status}"

