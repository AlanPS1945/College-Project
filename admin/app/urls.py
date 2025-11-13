from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing'),
    path('login/', views.login_view, name='login'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('add_course/', views.add_course, name='add_course'),
    path('add_student/', views.add_student, name='add_student'),
    path('show_details/', views.show_details, name='show_details'),
    path('edit_student/<int:id>/', views.edit_student, name='edit_student'),
    path('delete_student/<int:id>/', views.delete_student, name='delete_student'),
    path('add_teacher/', views.add_teacher, name='add_teacher'),
    path('teacher_page/', views.teacher_page, name='teacher_page'),
    # path('teacher_login_page/', views.teacher_login_page, name='teacher_login_page'),
    path('show_teachers_details/', views.show_teachers_details, name='show_teachers_details'),
    path('delete_teacher/<int:teacher_id>/', views.delete_teacher, name='delete_teacher'),
    path('profile/', views.profile, name='profile'),
    path('teacher/edit/<int:id>/', views.edit_teacher_profile, name='edit_teacher_profile'),
    path('teacher_dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('logout/', views.logout_view, name='logout'),
    path('show_student/', views.show_student, name='show_student'),
    path('edit_student/<int:id>/', views.edit_student, name='edit_student'),
    path('delete_student/<int:id>/', views.delete_student, name='delete_student'),
]
