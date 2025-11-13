from django.shortcuts import render, redirect, get_object_or_404
from .models import Course, Student, Teacher
from datetime import datetime
from django.http import JsonResponse
from django.contrib import messages
import re
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.contrib.auth.hashers import make_password
from django.contrib.auth.hashers import check_password
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError


def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')


def add_course(request):
    if request.method == 'POST':
        coursename = request.POST.get('coursename').strip()
        fees = request.POST.get('fees')

        # Check if course already exists
        if Course.objects.filter(coursename__iexact=coursename).exists():
            messages.warning(request, f"The course '{coursename}' already exists.")
        else:
            Course.objects.create(coursename=coursename, fees=fees)
            messages.success(request, "Course added successfully!")

        return redirect('add_course')

    return render(request, 'add_course.html')


def add_student(request):
    courses = Course.objects.all()

    if request.method == 'POST':
        name = request.POST.get('name')
        age = request.POST.get('age')
        address = request.POST.get('address')
        date = request.POST.get('date')
        course_id = request.POST.get('course')

        if name and age and address and date and course_id:
            course = Course.objects.get(id=course_id)
            Student.objects.create(
                name=name,
                age=age,
                address=address,
                date=date,
                course=course
            )
            # ✅ Add success message (stay on same page)
            messages.success(request, "Student added successfully!")
        else:
            messages.error(request, "Please fill all fields correctly.")

    return render(request, 'add_student.html', {'courses': courses})


def show_details(request):
    students = Student.objects.all()
    return render(request, 'show_details.html', {'students': students})


def edit_student(request, id):
    student = get_object_or_404(Student, id=id)
    courses = Course.objects.exclude(id=student.course.id)

    if request.method == 'POST':
        student.name = request.POST.get('name')
        student.age = request.POST.get('age')
        student.address = request.POST.get('address')

        date_str = request.POST.get('date')
        if date_str:
            student.date = datetime.strptime(date_str, '%Y-%m-%d').date()
        # else: keep the existing date (no change needed)

        course_id = request.POST.get('course')
        student.course = Course.objects.get(id=course_id)

        student.save()

        # Add success message
        messages.success(request, "Student details updated successfully!")

        # Redirect to student list page
        return redirect('show_student')  # <-- use 'show_student' URL name

    return render(request, 'edit_student.html', {'student': student, 'courses': courses})


def delete_student(request, id):
    student = get_object_or_404(Student, id=id)
    student.delete()
    return redirect('show_details')


# def add_teacher(request):
#     if request.method == 'POST':
#         firstname = request.POST.get('firstname')
#         lastname = request.POST.get('lastname')
#         username = request.POST.get('username')
#         address = request.POST.get('address')
#         age = request.POST.get('age')
#         email = request.POST.get('email')
#         phone = request.POST.get('phone')
#         password = request.POST.get('password')
#         confirm_password = request.POST.get('confirm_password')
#         course_id = request.POST.get('course')
#         image = request.FILES.get('image')

#         errors = {}

#         # Username validation
#         if Teacher.objects.filter(username=username).exists():
#             errors['username'] = "Username already exists."

#         # Phone number validation
#         if Teacher.objects.filter(phone=phone).exists():
#             errors['phone'] = "Phone number already exists."

#         # Email validation
#         if not email or '@' not in email or not email.endswith('.com'):
#             errors['email'] = "Enter a valid email address (must include '@' and end with '.com')."

#         # Password validation
#         if not password:
#             errors['password'] = "Password is required."
#         elif len(password) < 6:
#             errors['password'] = "Password must be at least 6 characters."
#         elif password != confirm_password:
#             errors['confirm_password'] = "Passwords do not match."

#         # Image validation
#         if not image:
#             errors['image'] = "Image is required."

#         # If any errors, return with previous data
#         if errors:
#             courses = Course.objects.all()
#             data = request.POST
#             return render(request, 'add_teacher.html', {'errors': errors, 'data': data, 'courses': courses})

#         # ✅ Save teacher if no errors
#         Teacher.objects.create(
#             firstname=firstname,
#             lastname=lastname,
#             username=username,
#             address=address,
#             age=age,
#             email=email,
#             phone=phone,
#             password=password,
#             course_id=course_id,
#             image=image
#         )
#         courses = Course.objects.all()
#         messages.success(request, "Teacher added successfully!")
#         return redirect('show_teachers_details') 

#     return render(request, 'add_teacher.html', {'courses': courses})

def add_teacher(request):
    courses = Course.objects.all()
    errors = {}
    data = {}

    if request.method == 'POST':
        data = request.POST
        firstname = request.POST.get('firstname')
        lastname = request.POST.get('lastname')
        username = request.POST.get('username')
        address = request.POST.get('address')
        age = request.POST.get('age')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        course_id = request.POST.get('course')
        image = request.FILES.get('image')

        # ✅ Validation
        if not firstname:
            errors['firstname'] = "First name is required."
        if not lastname:
            errors['lastname'] = "Last name is required."
        if not username:
            errors['username'] = "Username is required."
        elif Teacher.objects.filter(username=username).exists():
            errors['username'] = "Username already exists."
        if not age:
            errors['age'] = "Age is required."
        elif not age.isdigit() or int(age) <= 0:
            errors['age'] = "Enter a valid age."
        if not address:
            errors['address'] = "Address is required."
        if not phone:
            errors['phone'] = "Phone number is required."
        elif not phone.isdigit() or len(phone) != 10:
            errors['phone'] = "Phone number must be exactly 10 digits."
        elif Teacher.objects.filter(phone=phone).exists():
            errors['phone'] = "Phone number already exists."
        if not email or '@' not in email or not email.endswith('.com'):
            errors['email'] = "Enter a valid email address (must include '@' and end with '.com')."
        if not password:
            errors['password'] = "Password is required."
        elif len(password) < 6:
            errors['password'] = "Password must be at least 6 characters."
        elif password != confirm_password:
            errors['confirm_password'] = "Passwords do not match."
        if not image:
            errors['image'] = "Image is required."
        if not course_id:
            errors['course'] = "Please select a course."

        # ✅ If errors, reload form
        if errors:
            return render(request, 'add_teacher.html', {'errors': errors, 'data': data, 'courses': courses})

        # ✅ Save teacher
        Teacher.objects.create(
            firstname=firstname,
            lastname=lastname,
            username=username,
            address=address,
            age=age,
            email=email,
            phone=phone,
            password=make_password(password),
            course_id=course_id,
            image=image
        )

        # ✅ Success message and redirect to teacher_dashboard.html
        # messages.success(request, "Teacher added successfully!")
        return redirect('teacher_dashboard')

    # GET request
    return render(request, 'add_teacher.html', {'courses': courses})


def teacher_page(request):
    teachers = Teacher.objects.all()
    return render(request, 'teacher_page.html', {'teachers': teachers})


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Admin login
        if username == 'admin' and password == 'admin123':
            return redirect('admin_dashboard')

        try:
            teacher = Teacher.objects.get(username=username)
            if check_password(password, teacher.password):  # Verify hashed password
                request.session['teacher_id'] = teacher.id
                return redirect('teacher_dashboard')
            else:
                messages.error(request, "Incorrect password")
        except Teacher.DoesNotExist:
            messages.error(request, "Teacher not found")

    return render(request, 'login.html')

# Teacher profile page
def profile(request):
    teacher_id = request.session.get('teacher_id')
    if not teacher_id:
        messages.error(request, "Please log in first")
        return redirect('login')

    teacher = get_object_or_404(Teacher, id=teacher_id)
    return render(request, 'profile.html', {'teacher': teacher})


# Logout view
def logout_view(request):
    request.session.flush()  # clear all session data
    return redirect('login') 



def show_teachers_details(request):
    teachers = Teacher.objects.all()
    return render(request, 'show_teachers_details.html', {'teachers': teachers})


def edit_teacher(request, teacher_id):
    teacher = get_object_or_404(Teacher, id=teacher_id)
    courses = Course.objects.all()

    if request.method == 'POST':
        firstname = request.POST.get('firstname')
        lastname = request.POST.get('lastname')
        username = request.POST.get('username')
        address = request.POST.get('address')
        age = request.POST.get('age')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        course_id = request.POST.get('course')
        image = request.FILES.get('image')

        errors = {}

        # ✅ Email validation
        if not email:
            errors['email'] = "Email is required."
        elif '@' not in email or '.com' not in email:
            errors['email'] = "Email must contain '@' and end with '.com'."
        else:
            if Teacher.objects.filter(email=email).exclude(id=teacher.id).exists():
                errors['email'] = "This email is already in use."

        # ✅ Phone number validation
        if not phone:
            errors['phone'] = "Phone number is required."
        elif not phone.isdigit():
            errors['phone'] = "Phone number must contain only digits."
        elif len(phone) != 10:
            errors['phone'] = "Phone number must be exactly 10 digits."
        else:
            if Teacher.objects.filter(phone=phone).exclude(id=teacher.id).exists():
                errors['phone'] = "This phone number is already in use."

        # If validation errors exist, return them to the form
        if errors:
            return render(request, 'edit_teacher.html', {
                'teacher': teacher,
                'courses': courses,
                'errors': errors
            })

        # ✅ Save valid data
        teacher.firstname = firstname
        teacher.lastname = lastname
        teacher.username = username
        teacher.address = address
        teacher.age = age
        teacher.email = email
        teacher.phone = phone
        teacher.course_id = course_id

        if image:
            teacher.image = image

        teacher.save()
        messages.success(request, "Teacher details updated successfully!")
        return redirect('show_teachers_details')

    return render(request, 'edit_teacher.html', {'teacher': teacher, 'courses': courses})

def delete_teacher(request, teacher_id):  # <-- add teacher_id here
    teacher = get_object_or_404(Teacher, id=teacher_id)
    teacher.delete()
    messages.success(request, "Teacher deleted successfully.")
    return redirect('show_teachers_details')



# Edit teacher profile
def edit_teacher_profile(request, id):
    teacher = get_object_or_404(Teacher, id=id)
    
    if request.session.get('teacher_id') != teacher.id:
        messages.error(request, "You cannot edit other teacher profiles!")
        return redirect('profile')

    if request.method == "POST":
        teacher.firstname = request.POST.get('firstname')
        teacher.lastname = request.POST.get('lastname')
        teacher.username = request.POST.get('username')
        teacher.email = request.POST.get('email')
        teacher.phone = request.POST.get('phone')
        teacher.age = request.POST.get('age')
        teacher.address = request.POST.get('address')
        course_id = request.POST.get('course')
        teacher.course = Course.objects.get(id=course_id)

        if 'image' in request.FILES:
            teacher.image = request.FILES['image']

        
        teacher.save()
        # messages.success(request, "Profile updated successfully!")
        return redirect('profile')

    courses = Course.objects.all()
    return render(request, 'edit_teacher_profile.html', {'teacher': teacher, 'courses': courses})

# @login_required
def teacher_dashboard(request):
    teacher_id = request.session.get('teacher_id')
    if not teacher_id:
        return redirect('login')  # redirect if not logged in
    teacher = get_object_or_404(Teacher, id=teacher_id)
    return render(request, 'teacher_dashboard.html', {'teacher': teacher})

def show_student(request):
    students = Student.objects.all()
    return render(request, 'show_student.html', {'students': students})

def delete_student(request, id):
    student = get_object_or_404(Student, id=id)
    student.delete()
    messages.success(request, "Student deleted successfully!")
    return redirect('show_student')

def landing_page(request):
    return render(request, 'landing.html')