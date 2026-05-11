from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.main_page, name='main_page'),   # Main page after login
    path('teachers/', views.teachers_page, name='teachers_page'),  # Teachers page
    path('students/', views.students_page, name='students_page'),  # Students page
    path('teachers/add/', views.add_teacher, name='add_teacher'),
    path('teachers/edit/<int:teacher_id>/', views.edit_teacher, name='edit_teacher'),
    path('teachers/delete/<int:teacher_id>/', views.delete_teacher, name='delete_teacher'),
    path('students/add/', views.add_student, name='add_student'),
    path('students/edit/<int:student_id>/', views.edit_student, name='edit_student'),
    path('students/delete/<int:student_id>/', views.delete_student, name='delete_student'),
    path('students/data/', views.student_data, name='student_data'),
    path('export/pdf/', views.export_students_pdf, name='export_students_pdf'),
    path("export/excel/", views.export_students_excel, name="export_students_excel"),
    path('attendance/', views.attendance_page, name='attendance_page'),
    path('attendance-history/', views.attendance_history, name='attendance_history'),
    path('attendance-history/<str:date>/', views.edit_attendance, name='edit_attendance'),
    path("attendance/delete/<str:date>/", views.delete_attendance, name="delete_attendance"),
    path('ai/', views.ai_page, name='ai_page'),
    path('ai-chat/', views.ai_chat, name='ai_chat'),
]
