from django.contrib import admin
from .models import Teacher, Student
admin.site.site_header = "School Administration"
admin.site.site_title = "School Admin Portal"
admin.site.index_title = "Welcome to School Management System"

admin.site.register(Teacher)
admin.site.register(Student)
