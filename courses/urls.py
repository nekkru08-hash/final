from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('courses/', views.course_list, name='course-list'),
    path('course/<int:pk>/', views.course_detail, name='course-detail'),
    path('course-create/', views.course_create, name='course-create'),
    path('course-update/<int:pk>/', views.course_update, name='course-update'),
    path('course-delete/<int:pk>/', views.course_delete, name='course-delete'),
    path('course-open/<int:pk>/', views.course_open, name='course-open'),
    path('group-create/', views.group_create, name='group-create'),
    path('group-update/<int:pk>/', views.group_update, name='group-update'),
]
