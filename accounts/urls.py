# path связывает адрес страницы с функцией. Используем для каждой строки списка ниже.
from django.urls import path
# views — наши функции из файла views.py, они готовят ответ для браузера.
from . import views

# Список адресов приложения accounts, его подключает server/urls.py.
# В каждой строке: адрес, функция и имя. Имя нужно для ссылок: {% url 'login' %} или redirect('login').
# <int:pk> — число прямо в адресе: из /verify-code/5/ функция получит pk=5, то есть номер пользователя.
urlpatterns = [
    # Регистрация нового пользователя.
    path('register/', views.register, name='register'),
    # Страница, где вводят код из письма.
    path('verify-code/<int:pk>/', views.verify_code, name='verify-code'),
    # Отправить новый код, если старый не пришёл.
    path('resend-code/<int:pk>/', views.resend_code, name='resend-code'),
    # Вход и выход.
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    # Свой профиль: посмотреть и изменить.
    path('profile/', views.profile, name='profile'),
    path('profile-edit/', views.profile_edit, name='profile-edit'),
]
