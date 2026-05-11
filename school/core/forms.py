from django import forms
from .models import Teacher
from .models import Student

class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = ['name', 'subject', 'email']

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['name', 'roll_number', 'maths', 'physics', 'chemistry', 'biology', 'english']