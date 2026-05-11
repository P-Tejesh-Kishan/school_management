from google import genai
from django.http import JsonResponse
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Teacher, Student
from .forms import TeacherForm, StudentForm
from django.shortcuts import redirect
from django.db import models
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from django.http import HttpResponse
from .models import Student
import base64
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Image, Spacer
from openpyxl import Workbook
from django.http import HttpResponse
from .models import Attendance
from datetime import date
from django.shortcuts import render, redirect
from .models import Student, Attendance
from django.db.models import Count, Q
from .models import Attendance, Student
from django.shortcuts import render, redirect
from datetime import datetime
from django.shortcuts import redirect, get_list_or_404
from django.contrib import messages

def delete_attendance(request, date):
    selected_date = datetime.strptime(date, "%Y-%m-%d").date()

    # Delete all records for the selected date
    Attendance.objects.filter(date=selected_date).delete()

    messages.success(request, f"Attendance for {selected_date} deleted successfully.")
    return redirect('attendance_history')

def attendance_history(request):
    history = (
        Attendance.objects.values('date')
        .annotate(
            total_students=Count('student'),
            present_count=Count('id', filter=Q(status='Present')),
            absent_count=Count('id', filter=Q(status='Absent'))
        )
        .order_by('-date')
    )

    return render(request, 'core/attendance_history.html', {'history': history})

def edit_attendance(request, date):
    selected_date = datetime.strptime(date, "%Y-%m-%d").date()

    students = Student.objects.all()

    # Convert QuerySet → Dictionary (KEY FIX)
    records = Attendance.objects.filter(date=selected_date)
    attendance_records = {r.student.id: r for r in records}

    if request.method == "POST":
        for student in students:
            field_name = f"attendance_{student.id}"
            status = request.POST.get(field_name)

            if status:
                record, created = Attendance.objects.get_or_create(
                    student=student, date=selected_date
                )
                record.status = status
                record.save()

        return redirect('attendance_history')

    return render(request, "core/edit_attendance.html", {
        "students": students,
        "attendance_records": attendance_records,
        "date": selected_date,
    })




def attendance_page(request):
    students = Student.objects.all()

    selected_date = request.GET.get("date") or request.POST.get("date")

    if selected_date:
        try:
            selected_date = datetime.strptime(selected_date, "%Y-%m-%d").date()
        except:
            selected_date = None
    if not selected_date:
        selected_date = datetime.today().date()

    attendance_records = Attendance.objects.filter(date=selected_date)

    attendance_dict = {
        record.student_id: record.status
        for record in attendance_records
    }
    if request.method == "POST":
        for student in students:
            status = request.POST.get(f"status_{student.id}", "Absent")

            Attendance.objects.update_or_create(
                student=student,
                date=selected_date,
                defaults={"status": status}
            )

        return redirect("attendance_page")

    return render(request, "core/attendance_page.html", {
        "students": students,
        "selected_date": selected_date,
        "attendance_dict": attendance_dict
    })



def export_students_excel(request):
    wb = Workbook()
    ws = wb.active
    ws.title = "Students"

    # Header
    ws.append([
    "Name", "Roll No",
    "Maths", "Physics", "Chemistry", "Biology", "English",
    "Total Marks", "Percentage", "Grade"
])

    students = Student.objects.all()

    for student in students:
        # FIX — convert grade to actual value
        grade_value = (
            student.get_grade_display() if hasattr(student, "get_grade_display")
            else student.grade() if callable(student.grade)
            else student.grade
        )

        ws.append([
    student.name,
    student.roll_number,
    student.maths,
    student.physics,
    student.chemistry,
    student.biology,
    student.english,
    student.total_marks(),                 
    round(student.get_percentage(), 2),    
    grade_value,
])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="students.xlsx"'
    wb.save(response)

    return response


def export_students_pdf(request):
    if request.method == "POST":
        graph_image_base64 = request.POST.get("graphImage")

        # Decode the image
        graph_img_data = None
        if graph_image_base64:
            header, encoded = graph_image_base64.split(",", 1)
            graph_img_data = base64.b64decode(encoded)

        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="students.pdf"'

        doc = SimpleDocTemplate(response, pagesize=letter)
        elements = []

        # ---------- Add Chart Image ----------
        if graph_img_data:
            img = Image(BytesIO(graph_img_data), width=400, height=300)
            elements.append(img)
            elements.append(Spacer(1, 20))

        # ---------- Add Table Data ----------
        data = [
            ["Roll No", "Name", "Maths", "Physics", "Chemistry", "Biology", "English", "Total", "Percentage"]
        ]

        students = Student.objects.all()
        for s in students:
            total = s.total_marks()
            percentage = s.get_percentage()
            data.append([
                s.roll_number,
                s.name,
                s.maths,
                s.physics,
                s.chemistry,
                s.biology,
                s.english,
                total,
                f"{percentage:.2f}%"
            ])

        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))

        elements.append(table)
        doc.build(elements)

        return response


# Main Page after login

def main_page(request):
    return render(request, 'core/main_page.html')


# Teachers Page (placeholder for now)

def teachers_page(request):
    query = request.GET.get('q', '')

    teachers = Teacher.objects.all()

    # Search by name OR subject
    if query:
        teachers = teachers.filter(
            models.Q(name__icontains=query) |
            models.Q(subject__icontains=query)
        )

    return render(request, 'core/teachers_page.html', {
        'teachers': teachers,
        'query': query
    })

# Students Page (placeholder for now)

def students_page(request):
    query = request.GET.get('q', '')
    sort = request.GET.get('sort', '')

    students = Student.objects.all()

    # Search by name OR roll number
    if query:
        students = students.filter(
            models.Q(name__icontains=query) |
            models.Q(roll_number__icontains=query)
        )

    # Sort by highest total marks
    if sort == 'highest':
        students = sorted(students, key=lambda s: s.total_marks(), reverse=True)

    return render(request, 'core/students_page.html', {
        'students': students,
        'query': query,
        'sort': sort
    })



def add_teacher(request):
    if request.method == 'POST':
        form = TeacherForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('teachers_page')
    else:
        form = TeacherForm()
    return render(request, 'core/add_teacher.html', {'form': form})


def edit_teacher(request, teacher_id):
    teacher = Teacher.objects.get(id=teacher_id)
    if request.method == 'POST':
        form = TeacherForm(request.POST, instance=teacher)
        if form.is_valid():
            form.save()
            return redirect('teachers_page')
    else:
        form = TeacherForm(instance=teacher)
    return render(request, 'core/edit_teacher.html', {'form': form})


def delete_teacher(request, teacher_id):
    teacher = Teacher.objects.get(id=teacher_id)
    if request.method == 'POST':
        teacher.delete()
        return redirect('teachers_page')
    return render(request, 'core/delete_teacher.html', {'teacher': teacher})


def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('students_page')
    else:
        form = StudentForm()
    return render(request, 'core/add_student.html', {'form': form})

# Edit Student

def edit_student(request, student_id):
    student = Student.objects.get(id=student_id)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect('students_page')
    else:
        form = StudentForm(instance=student)
    return render(request, 'core/edit_student.html', {'form': form})

# Delete Student

def delete_student(request, student_id):
    student = Student.objects.get(id=student_id)
    if request.method == 'POST':
        student.delete()
        return redirect('students_page')
    return render(request, 'core/delete_student.html', {'student': student})


def student_data(request):
    students = Student.objects.all()

    # Calculate average marks for each subject
    if students:
        avg_maths = sum(s.maths for s in students) / len(students)
        avg_physics = sum(s.physics for s in students) / len(students)
        avg_chemistry = sum(s.chemistry for s in students) / len(students)
        avg_biology = sum(s.biology for s in students) / len(students)
        avg_english = sum(s.english for s in students) / len(students)
    else:
        avg_maths = avg_physics = avg_chemistry = avg_biology = avg_english = 0

    context = {
        'students': students,
        'avg_maths': avg_maths,
        'avg_physics': avg_physics,
        'avg_chemistry': avg_chemistry,
        'avg_biology': avg_biology,
        'avg_english': avg_english,
    }
    return render(request, 'core/student_data.html', context)
from django.shortcuts import render
from django.http import JsonResponse
from google import genai

from .models import Student, Teacher, Attendance


# 🔹 AI PAGE
def ai_page(request):
    return render(request, 'core/ai_page.html')


# 🔹 AI CHAT
import requests

import requests
from django.http import JsonResponse

def ai_chat(request):
    if request.method == "POST":
        user_message = request.POST.get("message")

        try:
            API_KEY = "AIzaSyA6SjPumYPgQxIfnkQayujCwjDtgkLu6Sg"  

            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"

            # 🔥 FETCH DATA
            students = Student.objects.all()
            teachers = Teacher.objects.all()
            attendance = Attendance.objects.all()

            student_data = ""
            for s in students:
                student_data += f"Name: {s.name}, Total: {s.total_marks()}, Percentage: {s.get_percentage():.2f}\n"

            teacher_data = ""
            for t in teachers:
                teacher_data += f"Name: {t.name}, Subject: {t.subject}\n"

            attendance_data = ""
            for a in attendance:
                attendance_data += f"Student: {a.student.name}, Status: {a.status}\n"

            context = f"""
You are an advanced AI assistant integrated into a school system.

You can:
- Answer general knowledge questions
- Use school database when relevant
- Explain concepts clearly like ChatGPT/Gemini

School database is optional reference data:

STUDENTS:
{student_data}

TEACHERS:
{teacher_data}

ATTENDANCE:
{attendance_data}
"""

            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": context},
                            {"text": "User Question: " + user_message}
            ]
        }
    ]
}

            # 🔥 API CALL
            response = requests.post(url, json=payload)

            print("STATUS:", response.status_code)
            print("RAW:", response.text)   # 👈 VERY IMPORTANT DEBUG

            result = response.json()

            # ✅ SAFE HANDLING
            if "candidates" in result:
                reply = result["candidates"][0]["content"]["parts"][0]["text"]
                return JsonResponse({"reply": reply})
            else:
                return JsonResponse({
                    "error": "API Error",
                    "details": result
                })

        except Exception as e:
            return JsonResponse({"error": str(e)})