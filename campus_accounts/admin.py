from django.contrib import admin
from .models import StudentProfile


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'student_registration_number', 'department')
    search_fields = ('user__username', 'user__email', 'student_registration_number', 'department')
    list_select_related = ('user',)
