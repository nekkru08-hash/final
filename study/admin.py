from django.contrib import admin
from .models import Lesson, Assignment, Submission


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'group', 'date']
    list_filter = ['group', 'date']


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['title', 'lesson', 'deadline', 'max_score']
    list_filter = ['deadline']


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ['assignment', 'student', 'status', 'score']
    list_filter = ['status']
