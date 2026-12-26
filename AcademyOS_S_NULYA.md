# AcademyOS — полный проект с нуля

## Инструкция для Claude в VS Code — прочитай целиком

1. Папка проекта **пустая**. Создаём проект с нуля, ровно по этому файлу.
2. Код вставляй **точно как написано**: без комментариев, ничего не добавляй и не меняй. Комментарии пользователь добавит потом отдельным промтом.
3. Работаем **по частям (1–10)**. После каждой части — **⛔ СТОП**. Git-команды не выполняй: коммит пользователь делает сам руками.
4. Если в части есть команды терминала — выполни их и покажи результат. После каждой части запусти `python manage.py check`.
5. Если написано «замени весь файл» — замени. Если «добавь в конец» — допиши в конец, не трогая остальное.

**9 моделей:** `accounts`: User, EmailCode · `courses`: Course, StudyGroup, Enrollment, Payment · `study`: Lesson, Assignment, Submission.

---

## Часть 1 — проект, приложения, настройки

Команды (Windows, Git Bash):
```bash
python -m venv .venv
source .venv/Scripts/activate
pip install django pillow python-dotenv
django-admin startproject server .
python manage.py startapp accounts
python manage.py startapp courses
python manage.py startapp study
mkdir -p templates/accounts templates/course templates/study static/css media
pip freeze > requirements.txt
```

**`.gitignore`**
```
.venv/
.env
__pycache__/
```

**`.env`** — секретный ключ скопируй из `server/settings.py` (строка `SECRET_KEY = "..."`) до замены файла:
```
SECRET_KEY=сюда-ключ-из-settings
GMAIL_USER=
APP_PASSWORD=
```

**`.env.example`**
```
SECRET_KEY=
GMAIL_USER=
APP_PASSWORD=
```

**`server/settings.py`** — замени весь файл:
```python
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

SECRET_KEY = os.getenv('SECRET_KEY')
GMAIL_USER = os.getenv('GMAIL_USER')
APP_PASSWORD = os.getenv('APP_PASSWORD')

DEBUG = True
ALLOWED_HOSTS = []

INSTALLED_APPS = [
    'accounts',
    'courses',
    'study',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'server.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'server.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = 'ru'
TIME_ZONE = 'Asia/Dushanbe'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

AUTH_USER_MODEL = 'accounts.User'
AUTHENTICATION_BACKENDS = ['accounts.backends.EmailOrUsername']
LOGIN_URL = 'login'

if GMAIL_USER:
    MAILERS = {
        'default': {
            'BACKEND': 'django.core.mail.backends.smtp.EmailBackend',
            'OPTIONS': {
                'host': 'smtp.gmail.com',
                'port': 587,
                'use_tls': True,
                'username': GMAIL_USER,
                'password': APP_PASSWORD,
            },
        },
    }
    DEFAULT_FROM_EMAIL = GMAIL_USER
else:
    MAILERS = {
        'default': {
            'BACKEND': 'django.core.mail.backends.console.EmailBackend',
        },
    }
```

**`server/urls.py`** — замени весь файл:
```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('', include('courses.urls')),
    path('', include('study.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

**`accounts/urls.py`**, **`courses/urls.py`**, **`study/urls.py`** — создай три файла, в каждом пока одинаково:
```python
urlpatterns = []
```

⚠️ `migrate` **пока не запускать** — сначала свой User (часть 2).

**Проверка:** `python manage.py check` без ошибок.

> ### ⛔ СТОП
> Остановись и ничего больше не делай. Напиши пользователю: «Часть готова. Проверь сайт, потом сам сделай коммит:
> `git add .` → `git commit -m "start project"` → `git push`. Напиши «дальше», когда будешь готов».
> **Git-команды сам не выполняй.**

---

## Часть 2 — свой пользователь (accounts)

**`accounts/models.py`**
```python
from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ROLE_CHOICES = [
        ('student', 'Студент'),
        ('teacher', 'Преподаватель'),
        ('admin', 'Администрация'),
    ]
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    phone = models.CharField(max_length=20, blank=True)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True)

    def __str__(self):
        return self.username


class EmailCode(models.Model):
    PURPOSE_CHOICES = [
        ('verify', 'Подтверждение почты'),
        ('reset', 'Сброс пароля'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='codes')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    purpose = models.CharField(max_length=10, choices=PURPOSE_CHOICES)

    def __str__(self):
        return f'{self.user.email} -- {self.code}'
```

**`accounts/admin.py`**
```python
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, EmailCode


class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'role']
    list_filter = ['role']
    fieldsets = UserAdmin.fieldsets + (
        ('Профиль', {'fields': ('role', 'phone', 'bio', 'avatar')}),
    )


admin.site.register(User, CustomUserAdmin)


@admin.register(EmailCode)
class EmailCodeAdmin(admin.ModelAdmin):
    list_display = ['user', 'code', 'purpose', 'created_at']
```

Команды:
```bash
python manage.py makemigrations accounts
python manage.py migrate
python manage.py createsuperuser
```


**Проверка:** `/admin/` → вход → «Пользователи» → открыть себя → в блоке «Профиль» поставить роль «Администрация».

> ### ⛔ СТОП
> Остановись и ничего больше не делай. Напиши пользователю: «Часть готова. Проверь сайт, потом сам сделай коммит:
> `git add .` → `git commit -m "add custom User"` → `git push`. Напиши «дальше», когда будешь готов».
> **Git-команды сам не выполняй.**

---

## Часть 3 — курсы, группы, записи, оплаты (модели courses)

**`courses/models.py`**
```python
from django.db import models
from django.conf import settings
from django.db.models import Sum


class Course(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    program = models.TextField()
    image = models.ImageField(upload_to='courses/', blank=True)
    price = models.PositiveIntegerField()
    months = models.PositiveSmallIntegerField()
    is_open = models.BooleanField(default=True)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    def full_price(self):
        return self.months * self.price


class StudyGroup(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='groups')
    name = models.CharField(max_length=30, unique=True)
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='teaching_groups', limit_choices_to={'role': 'teacher'})
    days = models.CharField(max_length=50)
    time = models.TimeField()
    room = models.CharField(max_length=20)
    start_date = models.DateField()
    end_date = models.DateField()
    max_students = models.PositiveSmallIntegerField()

    def __str__(self):
        return self.name

    def students_count(self):
        return self.enrollments.filter(status='studying').count()

    def places_left(self):
        return self.max_students - self.students_count()


class Enrollment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Заявка'),
        ('studying', 'Учится'),
        ('finished', 'Завершил'),
        ('cancelled', 'Отменена'),
    ]
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    group = models.ForeignKey(StudyGroup, on_delete=models.SET_NULL, null=True, blank=True, related_name='enrollments')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    final_score = models.PositiveSmallIntegerField(null=True, blank=True)
    finished_at = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.student.username} — {self.course.title}'

    def paid_total(self):
        result = self.payments.aggregate(total=Sum('amount'))
        return result['total'] or 0

    def debt(self):
        return self.course.full_price() - self.paid_total()


class Payment(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='payments')
    amount = models.PositiveIntegerField()
    paid_at = models.DateField()
    note = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f'{self.enrollment} — {self.amount}'
```

**`courses/admin.py`**
```python
from django.contrib import admin
from .models import Course, StudyGroup, Enrollment, Payment


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'price', 'months', 'is_open']
    list_filter = ['is_open']
    search_fields = ['title']


@admin.register(StudyGroup)
class StudyGroupAdmin(admin.ModelAdmin):
    list_display = ['name', 'course', 'teacher', 'days', 'time', 'max_students']
    list_filter = ['course', 'teacher']


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'group', 'status', 'final_score']
    list_filter = ['status', 'course']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['enrollment', 'amount', 'paid_at']
    list_filter = ['paid_at']
```

Команды: `python manage.py makemigrations courses` → `python manage.py migrate`

**Проверка:** в админке есть Courses, Study groups, Enrollments, Payments. В Users создай одного преподавателя (роль «Преподаватель») и одного студента.

> ### ⛔ СТОП
> Остановись и ничего больше не делай. Напиши пользователю: «Часть готова. Проверь сайт, потом сам сделай коммит:
> `git add .` → `git commit -m "add courses models"` → `git push`. Напиши «дальше», когда будешь готов».
> **Git-команды сам не выполняй.**

---

## Часть 4 — занятия, задания, работы (модели study)

**`study/models.py`**
```python
from django.db import models
from django.conf import settings
from courses.models import StudyGroup


class Lesson(models.Model):
    group = models.ForeignKey(StudyGroup, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=255)
    date = models.DateField()
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='lessons/', blank=True)
    link = models.URLField(blank=True)

    def __str__(self):
        return self.title


class Assignment(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='assignments')
    title = models.CharField(max_length=200)
    text = models.TextField()
    deadline = models.DateField()
    max_score = models.PositiveSmallIntegerField()

    def __str__(self):
        return self.title


class Submission(models.Model):
    STATUS_CHOICES = [
        ('sent', 'На проверке'),
        ('accepted', 'Принято'),
        ('returned', 'На доработку'),
    ]
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='submissions')
    text = models.TextField(blank=True)
    file = models.FileField(upload_to='submissions/', blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='sent')
    score = models.PositiveSmallIntegerField(null=True, blank=True)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.student.username} — {self.assignment.title}'

    def is_late(self):
        return self.updated_at.date() > self.assignment.deadline
```

**`study/admin.py`**
```python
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
```

Команды: `python manage.py makemigrations study` → `python manage.py migrate`

**Проверка:** в админке есть Lessons, Assignments, Submissions.

> ### ⛔ СТОП
> Остановись и ничего больше не делай. Напиши пользователю: «Часть готова. Проверь сайт, потом сам сделай коммит:
> `git add .` → `git commit -m "add study models"` → `git push`. Напиши «дальше», когда будешь готов».
> **Git-команды сам не выполняй.**

---

## Часть 5 — аккаунты: регистрация, код, вход, выход, профиль

**`templates/base.html`**
```html
<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}AcademyOS{% endblock %}</title>
</head>
<body>
  <nav>
    <a href="{% url 'home' %}">AcademyOS</a>
    {% if user.is_authenticated %}
      <a href="{% url 'profile' %}">Профиль</a>
      {% if user.is_staff %}
        <a href="{% url 'admin:index' %}">Админка</a>
      {% endif %}
      <span>({{ user.username }}, {{ user.get_role_display }})</span>
      <form method="post" action="{% url 'logout' %}" style="display:inline">
        {% csrf_token %}
        <button>Выход</button>
      </form>
    {% else %}
      <a href="{% url 'login' %}">Вход</a>
      <a href="{% url 'register' %}">Регистрация</a>
    {% endif %}
  </nav>
  <hr>

  {% block content %}{% endblock %}
</body>
</html>
```

**`templates/form.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>{{ title }}</h1>
  <form method="post" enctype="multipart/form-data">
    {% csrf_token %}
    {{ form.as_p }}
    <button>Сохранить</button>
  </form>
{% endblock %}
```

**`templates/confirm_delete.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Удалить «{{ object }}»?</h1>
  {% if error %}<p>{{ error }}</p>{% endif %}
  <form method="post">
    {% csrf_token %}
    <button>Да, удалить</button>
    <a href="{% url 'home' %}">Отмена</a>
  </form>
{% endblock %}
```

Временная главная (в части 6 заменим):

**`courses/views.py`**
```python
from django.shortcuts import render


def home(request):
    return render(request, 'course/home.html')
```

**`courses/urls.py`**
```python
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
]
```

**`templates/course/home.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>AcademyOS — учебный центр</h1>
{% endblock %}
```

Аккаунты:

**`accounts/backends.py`**
```python
from django.contrib.auth.backends import ModelBackend
from .models import User


class EmailOrUsername(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if '@' in username:
            user = User.objects.filter(email__iexact=username).first()
        else:
            user = User.objects.filter(username=username).first()
        if user and user.check_password(password) and user.is_active:
            return user
        return None
```

**`accounts/forms.py`**
```python
from django import forms
from .models import User


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone', 'avatar', 'bio']
        labels = {
            'first_name': 'Имя',
            'last_name': 'Фамилия',
            'phone': 'Телефон',
            'avatar': 'Аватар',
            'bio': 'О себе',
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone == '':
            return phone
        if not phone.startswith('+992') or len(phone) != 13:
            raise forms.ValidationError('Телефон в формате +992XXXXXXXXX')
        return phone
```

**`accounts/views.py`**
```python
import secrets
from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from .models import User, EmailCode
from .forms import ProfileForm


def send_code(user, purpose):
    EmailCode.objects.filter(user=user, purpose=purpose).delete()
    code = str(secrets.randbelow(900000) + 100000)
    EmailCode.objects.create(user=user, code=code, purpose=purpose)
    send_mail('Код AcademyOS', f'Ваш код: {code}', None, [user.email])


def register(request):
    error = ''

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        if User.objects.filter(username=username).exists():
            error = 'Такой логин уже занят'
        elif User.objects.filter(email__iexact=email).exists():
            error = 'Такая почта уже зарегистрирована'
        elif password != password2:
            error = 'Пароли не совпадают'
        elif len(password) < 8:
            error = 'Пароль должен быть не короче 8 символов'
        elif password.isdigit():
            error = 'Пароль не может быть только из цифр'
        else:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                is_active=False,
            )
            send_code(user, 'verify')
            return redirect('verify-code', user.pk)

    return render(request, 'accounts/register.html', {'error': error})


def verify_code(request, pk):
    user = get_object_or_404(User, pk=pk)
    error = ''

    if request.method == 'POST':
        code = request.POST.get('code')
        found = EmailCode.objects.filter(user=user, purpose='verify', code=code).exists()

        if found:
            user.is_active = True
            user.save()
            login(request, user)
            return redirect('home')
        else:
            error = 'Неверный код'

    return render(request, 'accounts/verify_code.html', {'person': user, 'error': error})


def resend_code(request, pk):
    user = get_object_or_404(User, pk=pk)
    send_code(user, 'verify')
    return redirect('verify-code', user.pk)


def login_view(request):
    error = ''

    if request.method == 'POST':
        login_text = request.POST.get('login')
        password = request.POST.get('password')
        user = authenticate(request, username=login_text, password=password)

        if user:
            login(request, user)
            return redirect('home')
        else:
            error = 'Неверная почта/логин или пароль'

    return render(request, 'accounts/login.html', {'error': error})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('home')


@login_required
def profile(request):
    return render(request, 'accounts/profile.html')


@login_required
def profile_edit(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)

    return render(request, 'accounts/profile_edit.html', {'form': form})
```

**`accounts/urls.py`**
```python
from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('verify-code/<int:pk>/', views.verify_code, name='verify-code'),
    path('resend-code/<int:pk>/', views.resend_code, name='resend-code'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile-edit/', views.profile_edit, name='profile-edit'),
]
```

**`templates/accounts/register.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Регистрация</h1>
  {% if error %}<p>{{ error }}</p>{% endif %}
  <form method="post">
    {% csrf_token %}
    <p>Логин: <input name="username" required></p>
    <p>Почта: <input type="email" name="email" required></p>
    <p>Пароль: <input type="password" name="password" required></p>
    <p>Пароль ещё раз: <input type="password" name="password2" required></p>
    <button>Зарегистрироваться</button>
  </form>
  <p>Уже есть аккаунт? <a href="{% url 'login' %}">Вход</a></p>
{% endblock %}
```

**`templates/accounts/verify_code.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Подтвердите почту</h1>
  <p>Мы отправили код на {{ person.email }}</p>
  {% if error %}<p>{{ error }}</p>{% endif %}
  <form method="post">
    {% csrf_token %}
    <p>Код: <input name="code" maxlength="6" required></p>
    <button>Подтвердить</button>
  </form>
  <p><a href="{% url 'resend-code' person.pk %}">Отправить новый код</a></p>
{% endblock %}
```

**`templates/accounts/login.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Вход</h1>
  {% if error %}<p>{{ error }}</p>{% endif %}
  <form method="post">
    {% csrf_token %}
    <p>Почта или логин: <input name="login" required></p>
    <p>Пароль: <input type="password" name="password" required></p>
    <button>Войти</button>
  </form>
  <p>Нет аккаунта? <a href="{% url 'register' %}">Регистрация</a></p>
{% endblock %}
```

**`templates/accounts/profile.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Профиль</h1>
  {% if user.avatar %}
    <img src="{{ user.avatar.url }}" width="120" alt="аватар">
  {% endif %}
  <p>Логин: {{ user.username }}</p>
  <p>Почта: {{ user.email }}</p>
  <p>Имя: {{ user.first_name }} {{ user.last_name }}</p>
  <p>Телефон: {{ user.phone|default:"не указан" }}</p>
  <p>Роль: {{ user.get_role_display }}</p>
  <p>О себе: {{ user.bio|default:"—" }}</p>
  <a href="{% url 'profile-edit' %}">Редактировать</a>
{% endblock %}
```

**`templates/accounts/profile_edit.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Редактировать профиль</h1>
  <form method="post" enctype="multipart/form-data">
    {% csrf_token %}
    {{ form.as_p }}
    <button>Сохранить</button>
  </form>
{% endblock %}
```


**Проверка:** регистрация → код в терминале → ввести → вошёл. Выход → вход по почте с большими буквами. Профиль: телефон `123` → ошибка, `+992901234567` → сохранился, аватар загружается.

> ### ⛔ СТОП
> Остановись и ничего больше не делай. Напиши пользователю: «Часть готова. Проверь сайт, потом сам сделай коммит:
> `git add .` → `git commit -m "register, verify code, login, profile"` → `git push`. Напиши «дальше», когда будешь готов».
> **Git-команды сам не выполняй.**

---

## Часть 6 — курсы и группы: каталог, страница курса, создать/изменить/удалить
**`courses/forms.py`**
```python
from django import forms
from .models import Course, StudyGroup


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title', 'description', 'program', 'image', 'price', 'months', 'is_open']
        labels = {
            'title': 'Название',
            'description': 'Описание',
            'program': 'Программа',
            'image': 'Картинка',
            'price': 'Цена в месяц',
            'months': 'Месяцев',
            'is_open': 'Набор открыт',
        }

    def clean_title(self):
        title = self.cleaned_data.get('title')
        if len(title) < 5:
            raise forms.ValidationError('Название — минимум 5 символов')
        return title

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price <= 0:
            raise forms.ValidationError('Цена должна быть больше 0')
        return price

    def clean_months(self):
        months = self.cleaned_data.get('months')
        if months < 1 or months > 24:
            raise forms.ValidationError('Срок — от 1 до 24 месяцев')
        return months


class GroupForm(forms.ModelForm):
    class Meta:
        model = StudyGroup
        fields = ['course', 'name', 'teacher', 'days', 'time', 'room', 'start_date', 'end_date', 'max_students']
        labels = {
            'course': 'Курс',
            'name': 'Название группы',
            'teacher': 'Преподаватель',
            'days': 'Дни',
            'time': 'Время (18:00)',
            'room': 'Кабинет',
            'start_date': 'Начало (2026-01-15)',
            'end_date': 'Конец (2026-05-15)',
            'max_students': 'Мест',
        }

    def clean_end_date(self):
        start = self.cleaned_data.get('start_date')
        end = self.cleaned_data.get('end_date')
        if start and end and end <= start:
            raise forms.ValidationError('Конец должен быть позже начала')
        return end

    def clean_max_students(self):
        value = self.cleaned_data.get('max_students')
        if value < 1:
            raise forms.ValidationError('Мест должно быть хотя бы 1')
        return value
```

**`courses/views.py`** — замени весь файл:
```python
from datetime import date
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.db.models import Avg, Count, Min, Max
from accounts.models import User
from .models import Course, StudyGroup, Enrollment
from .forms import CourseForm, GroupForm


def is_admin(user):
    return user.role == 'admin' or user.is_superuser


def home(request):
    new_courses = Course.objects.filter(is_open=True).order_by('-created_at')[:6]
    popular_courses = Course.objects.annotate(total=Count('enrollments')).order_by('-total')[:4]
    return render(request, 'course/home.html', {
        'new_courses': new_courses,
        'popular_courses': popular_courses,
    })


def course_list(request):
    courses = Course.objects.all()

    q = request.GET.get('q', '')
    price_min = request.GET.get('price_min', '')
    price_max = request.GET.get('price_max', '')
    max_months = request.GET.get('max_months', '')
    only_open = request.GET.get('only_open', '')
    sort = request.GET.get('sort', 'new')

    if q:
        courses = courses.filter(title__icontains=q)
    if price_min:
        courses = courses.filter(price__gte=price_min)
    if price_max:
        courses = courses.filter(price__lte=price_max)
    if max_months:
        courses = courses.filter(months__lte=max_months)
    if only_open:
        courses = courses.filter(is_open=True)

    if sort == 'cheap':
        courses = courses.order_by('price')
    elif sort == 'expensive':
        courses = courses.order_by('-price')
    elif sort == 'views':
        courses = courses.order_by('-views')
    elif sort == 'popular':
        courses = courses.annotate(total=Count('enrollments')).order_by('-total')
    else:
        courses = courses.order_by('-created_at')

    stats = courses.aggregate(
        count=Count('id'),
        min_price=Min('price'),
        max_price=Max('price'),
        avg_price=Avg('price'),
    )

    return render(request, 'course/course_list.html', {
        'courses': courses,
        'stats': stats,
        'q': q,
        'price_min': price_min,
        'price_max': price_max,
        'max_months': max_months,
        'only_open': only_open,
        'sort': sort,
    })


def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)

    course.views += 1
    course.save()

    groups = course.groups.select_related('teacher')

    graduates = course.enrollments.filter(status='finished')
    avg_score = graduates.aggregate(avg=Avg('final_score'))['avg']

    return render(request, 'course/course_detail.html', {
        'course': course,
        'groups': groups,
        'graduates_count': graduates.count(),
        'avg_score': avg_score,
    })


@login_required
def course_create(request):
    if not is_admin(request.user):
        raise Http404

    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save()
            return redirect('course-detail', course.pk)
    else:
        form = CourseForm()

    return render(request, 'form.html', {'form': form, 'title': 'Новый курс'})


@login_required
def course_update(request, pk):
    if not is_admin(request.user):
        raise Http404
    course = get_object_or_404(Course, pk=pk)

    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES, instance=course)
        if form.is_valid():
            form.save()
            return redirect('course-detail', course.pk)
    else:
        form = CourseForm(instance=course)

    return render(request, 'form.html', {'form': form, 'title': 'Изменить курс'})


@login_required
def course_delete(request, pk):
    if not is_admin(request.user):
        raise Http404
    course = get_object_or_404(Course, pk=pk)
    error = ''

    if request.method == 'POST':
        if course.enrollments.filter(status='studying').exists():
            error = 'Нельзя удалить: на курсе есть студенты'
        else:
            course.delete()
            return redirect('course-list')

    return render(request, 'confirm_delete.html', {'object': course, 'error': error})


@login_required
def course_open(request, pk):
    if not is_admin(request.user):
        raise Http404
    course = get_object_or_404(Course, pk=pk)

    if request.method == 'POST':
        course.is_open = not course.is_open
        course.save()

    return redirect('course-detail', course.pk)


@login_required
def group_create(request):
    if not is_admin(request.user):
        raise Http404

    if request.method == 'POST':
        form = GroupForm(request.POST)
        if form.is_valid():
            group = form.save()
            return redirect('course-detail', group.course.pk)
    else:
        form = GroupForm()

    return render(request, 'form.html', {'form': form, 'title': 'Новая группа'})


@login_required
def group_update(request, pk):
    if not is_admin(request.user):
        raise Http404
    group = get_object_or_404(StudyGroup, pk=pk)

    if request.method == 'POST':
        form = GroupForm(request.POST, instance=group)
        if form.is_valid():
            form.save()
            return redirect('course-detail', group.course.pk)
    else:
        form = GroupForm(instance=group)

    return render(request, 'form.html', {'form': form, 'title': 'Изменить группу'})
```

**`courses/urls.py`** — замени весь файл:
```python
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
```

**`templates/course/home.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>AcademyOS — учебный центр</h1>
  <form method="get" action="{% url 'course-list' %}">
    <input name="q" placeholder="Найти курс">
    <button>Найти</button>
  </form>

  <h2>Новые курсы</h2>
  {% for course in new_courses %}
    <p><a href="{% url 'course-detail' course.pk %}">{{ course.title }}</a> · {{ course.price }} сомони/мес · {{ course.months }} мес</p>
  {% empty %}
    <p>Курсов пока нет</p>
  {% endfor %}

  <h2>Популярные</h2>
  {% for course in popular_courses %}
    <p><a href="{% url 'course-detail' course.pk %}">{{ course.title }}</a> · записей: {{ course.total }}</p>
  {% endfor %}
{% endblock %}
```

**`templates/course/course_list.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Все курсы</h1>
  {% if user.role == 'admin' or user.is_superuser %}
    <p><a href="{% url 'course-create' %}">+ Добавить курс</a></p>
  {% endif %}

  <form method="get">
    <input name="q" value="{{ q }}" placeholder="Поиск по названию">
    Цена от <input type="number" name="price_min" value="{{ price_min }}">
    до <input type="number" name="price_max" value="{{ price_max }}">
    Макс. месяцев <input type="number" name="max_months" value="{{ max_months }}">
    <label><input type="checkbox" name="only_open" value="1" {% if only_open %}checked{% endif %}> Только открытые</label>
    <select name="sort">
      <option value="new" {% if sort == 'new' %}selected{% endif %}>Новые</option>
      <option value="cheap" {% if sort == 'cheap' %}selected{% endif %}>Дешевле</option>
      <option value="expensive" {% if sort == 'expensive' %}selected{% endif %}>Дороже</option>
      <option value="popular" {% if sort == 'popular' %}selected{% endif %}>Популярные</option>
      <option value="views" {% if sort == 'views' %}selected{% endif %}>Просматриваемые</option>
    </select>
    <button>Найти</button>
    <a href="{% url 'course-list' %}">Сбросить</a>
  </form>

  <p>Найдено: {{ stats.count }} · Цена от {{ stats.min_price|default:"—" }} до {{ stats.max_price|default:"—" }} · Средняя {{ stats.avg_price|floatformat:0|default:"—" }}</p>

  {% for course in courses %}
    <div>
      <h3><a href="{% url 'course-detail' course.pk %}">{{ course.title }}</a></h3>
      <p>{{ course.price }} сомони/мес · {{ course.months }} мес</p>
      {% if not course.is_open %}<p>НАБОР ЗАКРЫТ</p>{% endif %}
    </div>
  {% empty %}
    <p>Ничего не найдено</p>
  {% endfor %}
{% endblock %}
```

**`templates/course/course_detail.html`**
```html
{% extends 'base.html' %}
{% block content %}
  {% if course.image %}<img src="{{ course.image.url }}" width="300" alt="{{ course.title }}">{% endif %}
  <h1>{{ course.title }}</h1>
  {% if not course.is_open %}<p>НАБОР ЗАКРЫТ</p>{% endif %}

  <p>{{ course.description }}</p>
  <p>{{ course.price }} сомони/мес · {{ course.months }} мес · всего {{ course.full_price }} сомони</p>
  <p>Просмотров: {{ course.views }}</p>
  <p>Выпускников: {{ graduates_count }} · Средний балл: {{ avg_score|floatformat:1|default:"—" }}</p>

  <h2>Программа</h2>
  <p>{{ course.program|linebreaksbr }}</p>

  <h2>Группы</h2>
  {% for group in groups %}
    <p>
      {{ group.name }} · {{ group.teacher.username }} · {{ group.days }} {{ group.time }} · каб. {{ group.room }}
      · мест: {{ group.places_left }} из {{ group.max_students }}
      {% if group.places_left == 0 %}— МЕСТ НЕТ{% endif %}
      {% if user.role == 'admin' or user.is_superuser %}
        <a href="{% url 'group-update' group.pk %}">Изменить</a>
      {% endif %}
    </p>
  {% empty %}
    <p>Групп пока нет</p>
  {% endfor %}

  {% if user.role == 'admin' or user.is_superuser %}
    <hr>
    <a href="{% url 'course-update' course.pk %}">Изменить курс</a>
    <a href="{% url 'course-delete' course.pk %}">Удалить</a>
    <a href="{% url 'group-create' %}">+ Группа</a>
    <form method="post" action="{% url 'course-open' course.pk %}" style="display:inline">
      {% csrf_token %}
      <button>{% if course.is_open %}Закрыть набор{% else %}Открыть набор{% endif %}</button>
    </form>
  {% endif %}
{% endblock %}
```


**Проверка:** админ → `/courses/` → «+ Добавить курс» (название `abc` → ошибки) → курс создан → страница курса → «+ Группа» → «Изменить» группу → «Закрыть набор». Фильтры и сортировка в каталоге работают вместе. Студент открывает `/course-create/` → 404.

> ### ⛔ СТОП
> Остановись и ничего больше не делай. Напиши пользователю: «Часть готова. Проверь сайт, потом сам сделай коммит:
> `git add .` → `git commit -m "courses and groups"` → `git push`. Напиши «дальше», когда будешь готов».
> **Git-команды сам не выполняй.**

---

## Часть 7 — записи: записаться, «Моя учёба», заявки для админа

**`courses/views.py`** — добавь в конец файла:
```python
@login_required
def enroll(request, pk):
    course = get_object_or_404(Course, pk=pk)

    if request.method != 'POST':
        return redirect('course-detail', course.pk)

    if request.user.role != 'student':
        return redirect('course-detail', course.pk)

    if not course.is_open:
        return redirect('course-detail', course.pk)

    already = Enrollment.objects.filter(
        student=request.user, course=course, status__in=['pending', 'studying']
    ).exists()
    if already:
        return redirect('course-detail', course.pk)

    Enrollment.objects.create(student=request.user, course=course)
    return redirect('my-study')


@login_required
def enrollment_cancel(request, pk):
    enrollment = get_object_or_404(Enrollment, pk=pk, student=request.user, status='pending')

    if request.method == 'POST':
        enrollment.status = 'cancelled'
        enrollment.save()

    return redirect('my-study')


@login_required
def my_study(request):
    enrollments = request.user.enrollments.select_related('course', 'group').order_by('-created_at')

    submissions = request.user.submissions.select_related('assignment').order_by('-created_at')

    avg_score = submissions.filter(status='accepted').aggregate(avg=Avg('score'))['avg']

    return render(request, 'course/my_study.html', {
        'enrollments': enrollments,
        'submissions': submissions,
        'avg_score': avg_score,
    })


@login_required
def enrollment_list(request):
    if not is_admin(request.user):
        raise Http404

    status = request.GET.get('status')

    enrollments = Enrollment.objects.select_related('student', 'course', 'group').order_by('-created_at')

    if status:
        enrollments = enrollments.filter(status=status)

    return render(request, 'course/enrollment_list.html', {
        'enrollments': enrollments,
        'status': status,
    })


@login_required
def enrollment_approve(request, pk):
    if not is_admin(request.user):
        raise Http404

    enrollment = get_object_or_404(Enrollment, pk=pk, status='pending')

    groups = enrollment.course.groups.all()
    error = ''

    if request.method == 'POST':
        group_id = request.POST.get('group')
        group = get_object_or_404(StudyGroup, pk=group_id, course=enrollment.course)

        if group.places_left() <= 0:
            error = 'В этой группе нет свободных мест'
        else:
            enrollment.group = group
            enrollment.status = 'studying'
            enrollment.save()
            return redirect('enrollment-list')

    return render(request, 'course/enrollment_approve.html', {
        'enrollment': enrollment,
        'groups': groups,
        'error': error,
    })


@login_required
def enrollment_reject(request, pk):
    if not is_admin(request.user):
        raise Http404

    enrollment = get_object_or_404(Enrollment, pk=pk, status__in=['pending', 'studying'])

    if request.method == 'POST':
        enrollment.status = 'cancelled'
        enrollment.save()

    return redirect('enrollment-list')


@login_required
def enrollment_finish(request, pk):
    if not is_admin(request.user):
        raise Http404

    enrollment = get_object_or_404(Enrollment, pk=pk, status='studying')
    error = ''

    if request.method == 'POST':
        score = request.POST.get('final_score', '')

        if not score.isdigit() or int(score) > 100:
            error = 'Балл — число от 0 до 100'
        else:
            enrollment.final_score = int(score)
            enrollment.finished_at = date.today()
            enrollment.status = 'finished'
            enrollment.save()
            return redirect('enrollment-list')

    return render(request, 'course/enrollment_finish.html', {
        'enrollment': enrollment,
        'error': error,
    })
```

**`courses/urls.py`** — добавь в `urlpatterns`:
```python
    path('enroll/<int:pk>/', views.enroll, name='enroll'),
    path('enrollment-cancel/<int:pk>/', views.enrollment_cancel, name='enrollment-cancel'),
    path('my-study/', views.my_study, name='my-study'),
    path('enrollments/', views.enrollment_list, name='enrollment-list'),
    path('enrollment-approve/<int:pk>/', views.enrollment_approve, name='enrollment-approve'),
    path('enrollment-reject/<int:pk>/', views.enrollment_reject, name='enrollment-reject'),
    path('enrollment-finish/<int:pk>/', views.enrollment_finish, name='enrollment-finish'),
```

**`templates/course/course_detail.html`** — вставь кнопку «Записаться» сразу после строки с «Выпускников…»:
```html
  {% if user.is_authenticated and user.role == 'student' and course.is_open %}
    <form method="post" action="{% url 'enroll' course.pk %}">
      {% csrf_token %}
      <button>Записаться</button>
    </form>
  {% endif %}
```

**`templates/course/my_study.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Моя учёба</h1>

  <h2>Мои курсы</h2>
  {% for e in enrollments %}
    <div>
      <h3>{{ e.course.title }}</h3>
      <p>Статус: {{ e.get_status_display }}</p>
      <p>Группа: {{ e.group.name|default:"ещё не назначена" }}</p>
      <p>Оплачено: {{ e.paid_total }} из {{ e.course.full_price }} · Долг: {{ e.debt }}</p>
      {% if e.status == 'finished' %}
        <p>Итоговый балл: {{ e.final_score }} · Завершил: {{ e.finished_at }}</p>
      {% endif %}
      {% if e.status == 'pending' %}
        <form method="post" action="{% url 'enrollment-cancel' e.pk %}">
          {% csrf_token %}
          <button>Отменить заявку</button>
        </form>
      {% endif %}
    </div>
  {% empty %}
    <p>Вы ещё не записаны ни на один курс. <a href="{% url 'course-list' %}">Посмотреть курсы</a></p>
  {% endfor %}

  <h2>Мои работы</h2>
  <p>Средний балл: {{ avg_score|floatformat:1|default:"—" }}</p>
  {% for s in submissions %}
    <p>
      <a href="{% url 'assignment-detail' s.assignment.pk %}">{{ s.assignment.title }}</a>
      · {{ s.get_status_display }}
      {% if s.score is not None %}· {{ s.score }} из {{ s.assignment.max_score }}{% endif %}
      {% if s.comment %}· «{{ s.comment }}»{% endif %}
    </p>
  {% empty %}
    <p>Работ пока нет</p>
  {% endfor %}
{% endblock %}
```

**`templates/course/enrollment_list.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Заявки и записи</h1>

  <p>
    <a href="?status=pending">Заявки</a> ·
    <a href="?status=studying">Учатся</a> ·
    <a href="?status=finished">Завершили</a> ·
    <a href="?status=cancelled">Отменены</a> ·
    <a href="?status=">Все</a>
  </p>

  {% for e in enrollments %}
    <p>
      {{ e.student.username }} · {{ e.course.title }} · {{ e.get_status_display }}
      {% if e.group %}· группа {{ e.group.name }}{% endif %}
      · долг {{ e.debt }}

      {% if e.status == 'pending' %}
        <a href="{% url 'enrollment-approve' e.pk %}">Зачислить</a>
      {% endif %}
      {% if e.status == 'studying' %}
        <a href="{% url 'enrollment-finish' e.pk %}">Завершить</a>
      {% endif %}
      {% if e.status == 'pending' or e.status == 'studying' %}
        <form method="post" action="{% url 'enrollment-reject' e.pk %}" style="display:inline">
          {% csrf_token %}
          <button>{% if e.status == 'pending' %}Отклонить{% else %}Отчислить{% endif %}</button>
        </form>
      {% endif %}
    </p>
  {% empty %}
    <p>Нет записей</p>
  {% endfor %}
{% endblock %}
```

**`templates/course/enrollment_approve.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Зачислить: {{ enrollment.student.username }} — {{ enrollment.course.title }}</h1>
  {% if error %}<p>{{ error }}</p>{% endif %}

  {% if groups %}
    <form method="post">
      {% csrf_token %}
      <select name="group" required>
        {% for g in groups %}
          <option value="{{ g.pk }}">{{ g.name }} · {{ g.teacher.username }} · мест: {{ g.places_left }}</option>
        {% endfor %}
      </select>
      <button>Зачислить</button>
    </form>
  {% else %}
    <p>У этого курса ещё нет групп. Сначала создайте группу на странице курса.</p>
  {% endif %}
{% endblock %}
```

**`templates/course/enrollment_finish.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Завершить курс: {{ enrollment.student.username }} — {{ enrollment.course.title }}</h1>
  {% if error %}<p>{{ error }}</p>{% endif %}
  <form method="post">
    {% csrf_token %}
    <p>Итоговый балл (0–100): <input type="number" name="final_score" min="0" max="100" required></p>
    <button>Завершить</button>
  </form>
{% endblock %}
```


**Проверка:** студент → курс → «Записаться» → `/my-study/` статус «Заявка». Админ → `/enrollments/` → «Зачислить» в группу → «Учится». Группа на 1 место занята → второго не зачислить. Оплату внеси в админке → в «Моей учёбе» долг уменьшился. «Завершить» с баллом 95.

> ### ⛔ СТОП
> Остановись и ничего больше не делай. Напиши пользователю: «Часть готова. Проверь сайт, потом сам сделай коммит:
> `git add .` → `git commit -m "enrollments: enroll, approve, finish"` → `git push`. Напиши «дальше», когда будешь готов».
> **Git-команды сам не выполняй.**

---

## Часть 8 — учёба: группы, занятия, задания, сдача и проверка

**`study/forms.py`**
```python
from datetime import date
from django import forms
from .models import Lesson, Assignment, Submission


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['title', 'date', 'description', 'file', 'link']
        labels = {
            'title': 'Тема',
            'date': 'Дата (2026-01-15)',
            'description': 'Описание',
            'file': 'Файл (pdf, презентация)',
            'link': 'Ссылка (видео, статья)',
        }


class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ['title', 'text', 'deadline', 'max_score']
        labels = {
            'title': 'Название',
            'text': 'Что сделать',
            'deadline': 'Срок сдачи (2026-01-20)',
            'max_score': 'Максимальный балл',
        }

    def clean_deadline(self):
        deadline = self.cleaned_data.get('deadline')
        if deadline < date.today():
            raise forms.ValidationError('Срок не может быть в прошлом')
        return deadline

    def clean_max_score(self):
        max_score = self.cleaned_data.get('max_score')
        if max_score < 1 or max_score > 100:
            raise forms.ValidationError('Балл — от 1 до 100')
        return max_score


class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['text', 'file']
        labels = {
            'text': 'Ответ текстом',
            'file': 'Или файл',
        }

    def clean(self):
        cleaned_data = super().clean()
        if not cleaned_data.get('text') and not cleaned_data.get('file'):
            raise forms.ValidationError('Напишите ответ или прикрепите файл')
        return cleaned_data
```

**`study/views.py`**
```python
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import Http404
from courses.models import StudyGroup, Enrollment
from courses.views import is_admin
from .models import Lesson, Assignment, Submission
from .forms import LessonForm, AssignmentForm, SubmissionForm


def is_teacher_of(user, group):
    return group.teacher == user or is_admin(user)


def is_student_of(user, group):
    return Enrollment.objects.filter(student=user, group=group, status='studying').exists()


@login_required
def my_groups(request):
    if is_admin(request.user):
        groups = StudyGroup.objects.all()
    elif request.user.role == 'teacher':
        groups = request.user.teaching_groups.all()
    else:
        groups = StudyGroup.objects.filter(enrollments__student=request.user, enrollments__status='studying')

    groups = groups.select_related('course', 'teacher')
    return render(request, 'study/my_groups.html', {'groups': groups})


@login_required
def group_detail(request, pk):
    group = get_object_or_404(StudyGroup, pk=pk)

    teacher = is_teacher_of(request.user, group)
    if not teacher and not is_student_of(request.user, group):
        raise Http404

    lessons = group.lessons.order_by('-date')
    students = group.enrollments.filter(status='studying').select_related('student')

    return render(request, 'study/group_detail.html', {
        'group': group,
        'lessons': lessons,
        'students': students,
        'is_teacher': teacher,
    })


@login_required
def lesson_create(request, pk):
    group = get_object_or_404(StudyGroup, pk=pk)
    if not is_teacher_of(request.user, group):
        raise Http404

    if request.method == 'POST':
        form = LessonForm(request.POST, request.FILES)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.group = group
            lesson.save()
            return redirect('group-detail', group.pk)
    else:
        form = LessonForm()

    return render(request, 'form.html', {'form': form, 'title': f'Новое занятие — {group.name}'})


@login_required
def lesson_detail(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    group = lesson.group

    teacher = is_teacher_of(request.user, group)
    if not teacher and not is_student_of(request.user, group):
        raise Http404

    assignments = lesson.assignments.all()

    return render(request, 'study/lesson_detail.html', {
        'lesson': lesson,
        'assignments': assignments,
        'is_teacher': teacher,
    })


@login_required
def assignment_create(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    if not is_teacher_of(request.user, lesson.group):
        raise Http404

    if request.method == 'POST':
        form = AssignmentForm(request.POST)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.lesson = lesson
            assignment.save()
            return redirect('lesson-detail', lesson.pk)
    else:
        form = AssignmentForm()

    return render(request, 'form.html', {'form': form, 'title': f'Новое задание — {lesson.title}'})


@login_required
def assignment_detail(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    group = assignment.lesson.group

    teacher = is_teacher_of(request.user, group)
    if not teacher and not is_student_of(request.user, group):
        raise Http404

    if teacher:
        submissions = assignment.submissions.select_related('student').order_by('-updated_at')
        return render(request, 'study/assignment_detail.html', {
            'assignment': assignment,
            'submissions': submissions,
            'is_teacher': True,
        })

    my_submission = assignment.submissions.filter(student=request.user).first()
    can_submit = my_submission is None or my_submission.status == 'returned'

    return render(request, 'study/assignment_detail.html', {
        'assignment': assignment,
        'my_submission': my_submission,
        'can_submit': can_submit,
        'form': SubmissionForm(),
        'is_teacher': False,
    })


@login_required
def submit(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    if not is_student_of(request.user, assignment.lesson.group):
        raise Http404

    if request.method != 'POST':
        return redirect('assignment-detail', assignment.pk)

    my_submission = assignment.submissions.filter(student=request.user).first()

    if my_submission and my_submission.status != 'returned':
        return redirect('assignment-detail', assignment.pk)

    form = SubmissionForm(request.POST, request.FILES, instance=my_submission)
    if form.is_valid():
        submission = form.save(commit=False)
        submission.assignment = assignment
        submission.student = request.user
        submission.status = 'sent'
        submission.save()
        return redirect('assignment-detail', assignment.pk)

    return render(request, 'study/assignment_detail.html', {
        'assignment': assignment,
        'my_submission': my_submission,
        'can_submit': True,
        'form': form,
        'is_teacher': False,
    })


@login_required
def check_list(request):
    if is_admin(request.user):
        submissions = Submission.objects.filter(status='sent')
    elif request.user.role == 'teacher':
        submissions = Submission.objects.filter(
            status='sent', assignment__lesson__group__teacher=request.user
        )
    else:
        raise Http404

    submissions = submissions.select_related('student', 'assignment').order_by('created_at')
    return render(request, 'study/check_list.html', {'submissions': submissions})


@login_required
def grade(request, pk):
    submission = get_object_or_404(Submission, pk=pk, status='sent')
    assignment = submission.assignment
    if not is_teacher_of(request.user, assignment.lesson.group):
        raise Http404

    if request.method != 'POST':
        return redirect('assignment-detail', assignment.pk)

    action = request.POST.get('action')
    score = request.POST.get('score', '')
    submission.comment = request.POST.get('comment', '')

    if action == 'return':
        submission.status = 'returned'
        submission.save()

    if action == 'accept' and score.isdigit() and int(score) <= assignment.max_score:
        submission.score = int(score)
        submission.status = 'accepted'
        submission.save()

    return redirect('assignment-detail', assignment.pk)
```

**`study/urls.py`**
```python
from django.urls import path
from . import views

urlpatterns = [
    path('my-groups/', views.my_groups, name='my-groups'),
    path('group/<int:pk>/', views.group_detail, name='group-detail'),
    path('lesson-create/<int:pk>/', views.lesson_create, name='lesson-create'),
    path('lesson/<int:pk>/', views.lesson_detail, name='lesson-detail'),
    path('assignment-create/<int:pk>/', views.assignment_create, name='assignment-create'),
    path('assignment/<int:pk>/', views.assignment_detail, name='assignment-detail'),
    path('submit/<int:pk>/', views.submit, name='submit'),
    path('check/', views.check_list, name='check-list'),
    path('grade/<int:pk>/', views.grade, name='grade'),
]
```

**`templates/study/my_groups.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Мои группы</h1>
  {% for g in groups %}
    <p>
      <a href="{% url 'group-detail' g.pk %}">{{ g.name }}</a>
      · {{ g.course.title }} · {{ g.teacher.username }} · {{ g.days }} {{ g.time }}
    </p>
  {% empty %}
    <p>Групп нет</p>
  {% endfor %}
{% endblock %}
```

**`templates/study/group_detail.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Группа {{ group.name }}</h1>
  <p>{{ group.course.title }} · {{ group.teacher.username }} · {{ group.days }} {{ group.time }} · каб. {{ group.room }}</p>

  {% if is_teacher %}
    <p><a href="{% url 'lesson-create' group.pk %}">+ Занятие</a></p>
  {% endif %}

  <h2>Занятия</h2>
  {% for lesson in lessons %}
    <p><a href="{% url 'lesson-detail' lesson.pk %}">{{ lesson.date }} — {{ lesson.title }}</a></p>
  {% empty %}
    <p>Занятий пока нет</p>
  {% endfor %}

  <h2>Студенты ({{ students|length }} из {{ group.max_students }})</h2>
  {% for e in students %}
    <p>{{ e.student.username }}</p>
  {% empty %}
    <p>Студентов пока нет</p>
  {% endfor %}
{% endblock %}
```

**`templates/study/lesson_detail.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>{{ lesson.title }}</h1>
  <p>{{ lesson.date }} · группа <a href="{% url 'group-detail' lesson.group.pk %}">{{ lesson.group.name }}</a></p>
  <p>{{ lesson.description|linebreaksbr }}</p>
  {% if lesson.file %}<p><a href="{{ lesson.file.url }}">Скачать файл</a></p>{% endif %}
  {% if lesson.link %}<p><a href="{{ lesson.link }}" target="_blank">Ссылка</a></p>{% endif %}

  <h2>Задания</h2>
  {% if is_teacher %}
    <p><a href="{% url 'assignment-create' lesson.pk %}">+ Задание</a></p>
  {% endif %}
  {% for a in assignments %}
    <p><a href="{% url 'assignment-detail' a.pk %}">{{ a.title }}</a> · до {{ a.deadline }} · макс. {{ a.max_score }}</p>
  {% empty %}
    <p>Заданий нет</p>
  {% endfor %}
{% endblock %}
```

**`templates/study/assignment_detail.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>{{ assignment.title }}</h1>
  <p>Занятие: <a href="{% url 'lesson-detail' assignment.lesson.pk %}">{{ assignment.lesson.title }}</a></p>
  <p>Срок: {{ assignment.deadline }} · Максимум: {{ assignment.max_score }} баллов</p>
  <p>{{ assignment.text|linebreaksbr }}</p>

  {% if is_teacher %}
    <h2>Работы студентов</h2>
    {% for s in submissions %}
      <div>
        <p>
          <b>{{ s.student.username }}</b> · {{ s.get_status_display }}
          {% if s.is_late %}· ОПОЗДАНИЕ{% endif %}
          {% if s.score is not None %}· {{ s.score }} баллов{% endif %}
        </p>
        {% if s.text %}<p>{{ s.text|linebreaksbr }}</p>{% endif %}
        {% if s.file %}<p><a href="{{ s.file.url }}">Файл</a></p>{% endif %}

        {% if s.status == 'sent' %}
          <form method="post" action="{% url 'grade' s.pk %}">
            {% csrf_token %}
            Балл: <input type="number" name="score" min="0" max="{{ assignment.max_score }}">
            Комментарий: <input name="comment">
            <button name="action" value="accept">Принять</button>
            <button name="action" value="return">На доработку</button>
          </form>
        {% endif %}
      </div>
    {% empty %}
      <p>Работ пока нет</p>
    {% endfor %}

  {% else %}
    <h2>Моя работа</h2>
    {% if my_submission %}
      <p>Статус: {{ my_submission.get_status_display }}</p>
      {% if my_submission.score is not None %}<p>Балл: {{ my_submission.score }} из {{ assignment.max_score }}</p>{% endif %}
      {% if my_submission.comment %}<p>Комментарий преподавателя: {{ my_submission.comment }}</p>{% endif %}
    {% endif %}

    {% if can_submit %}
      <form method="post" action="{% url 'submit' assignment.pk %}" enctype="multipart/form-data">
        {% csrf_token %}
        {{ form.as_p }}
        <button>{% if my_submission %}Пересдать{% else %}Сдать{% endif %}</button>
      </form>
    {% endif %}
  {% endif %}
{% endblock %}
```

**`templates/study/check_list.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Работы на проверку</h1>
  {% for s in submissions %}
    <p>
      {{ s.student.username }} · <a href="{% url 'assignment-detail' s.assignment.pk %}">{{ s.assignment.title }}</a>
      · сдано {{ s.updated_at|date:"d.m.Y H:i" }}
      {% if s.is_late %}· ОПОЗДАНИЕ{% endif %}
    </p>
  {% empty %}
    <p>Нечего проверять 🎉</p>
  {% endfor %}
{% endblock %}
```


**Проверка:** преподаватель → `/my-groups/` → группа → «+ Занятие» → «+ Задание». Студент → задание → «Сдать». Преподаватель → `/check/` → «На доработку» → студент «Пересдать» → «Принять» с баллом. Чужой преподаватель → 404.

> ### ⛔ СТОП
> Остановись и ничего больше не делай. Напиши пользователю: «Часть готова. Проверь сайт, потом сам сделай коммит:
> `git add .` → `git commit -m "lessons, assignments, grading"` → `git push`. Напиши «дальше», когда будешь готов».
> **Git-команды сам не выполняй.**

---

## Часть 9 — статистика и полное меню

**`courses/views.py`** — добавь в конец файла:
```python
def stats(request):
    courses_count = Course.objects.count()
    groups_count = StudyGroup.objects.count()
    studying_count = Enrollment.objects.filter(status='studying').count()
    finished_count = Enrollment.objects.filter(status='finished').count()

    avg_final = Enrollment.objects.filter(status='finished').aggregate(avg=Avg('final_score'))['avg']

    pending_count = Enrollment.objects.filter(status='pending').count()
    cancelled_count = Enrollment.objects.filter(status='cancelled').count()

    top_courses = Course.objects.annotate(total=Count('enrollments')).order_by('-total')[:5]

    top_teachers = User.objects.filter(role='teacher').annotate(total=Count('teaching_groups')).order_by('-total')[:5]

    return render(request, 'course/stats.html', {
        'courses_count': courses_count,
        'groups_count': groups_count,
        'studying_count': studying_count,
        'finished_count': finished_count,
        'avg_final': avg_final,
        'pending_count': pending_count,
        'cancelled_count': cancelled_count,
        'top_courses': top_courses,
        'top_teachers': top_teachers,
    })
```

**`courses/urls.py`** — добавь в `urlpatterns`:
```python
    path('stats/', views.stats, name='stats'),
```

**`templates/course/stats.html`**
```html
{% extends 'base.html' %}
{% block content %}
  <h1>Статистика</h1>

  <p>Курсов: {{ courses_count }} · Групп: {{ groups_count }}</p>
  <p>Учатся сейчас: {{ studying_count }} · Выпускников: {{ finished_count }}</p>
  <p>Средний итоговый балл: {{ avg_final|floatformat:1|default:"—" }}</p>

  <h2>Записи по статусам</h2>
  <p>Заявки: {{ pending_count }}</p>
  <p>Учатся: {{ studying_count }}</p>
  <p>Завершили: {{ finished_count }}</p>
  <p>Отменены: {{ cancelled_count }}</p>

  <h2>Топ-5 курсов</h2>
  {% for c in top_courses %}
    <p><a href="{% url 'course-detail' c.pk %}">{{ c.title }}</a> — {{ c.total }} записей</p>
  {% endfor %}

  <h2>Топ-5 преподавателей</h2>
  {% for t in top_teachers %}
    <p>{{ t.username }} — {{ t.total }} групп</p>
  {% endfor %}
{% endblock %}
```

**`templates/base.html`** — замени весь файл:
```html
<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}AcademyOS{% endblock %}</title>
</head>
<body>
  <nav>
    <a href="{% url 'home' %}">AcademyOS</a>
    <a href="{% url 'course-list' %}">Курсы</a>
    <a href="{% url 'stats' %}">Статистика</a>

    {% if user.is_authenticated %}
      <a href="{% url 'my-groups' %}">Мои группы</a>
      {% if user.role == 'student' %}
        <a href="{% url 'my-study' %}">Моя учёба</a>
      {% endif %}
      {% if user.role == 'teacher' or user.role == 'admin' or user.is_superuser %}
        <a href="{% url 'check-list' %}">Проверить</a>
      {% endif %}
      {% if user.role == 'admin' or user.is_superuser %}
        <a href="{% url 'enrollment-list' %}">Заявки</a>
      {% endif %}
      <a href="{% url 'profile' %}">Профиль</a>
      {% if user.is_staff %}
        <a href="{% url 'admin:index' %}">Админка</a>
      {% endif %}
      <span>({{ user.username }}, {{ user.get_role_display }})</span>
      <form method="post" action="{% url 'logout' %}" style="display:inline">
        {% csrf_token %}
        <button>Выход</button>
      </form>
    {% else %}
      <a href="{% url 'login' %}">Вход</a>
      <a href="{% url 'register' %}">Регистрация</a>
    {% endif %}
  </nav>
  <hr>

  {% block content %}{% endblock %}
</body>
</html>
```


**Проверка:** `/stats/` открывается без входа. Меню: студент видит «Моя учёба», преподаватель «Проверить», админ «Заявки».

> ### ⛔ СТОП
> Остановись и ничего больше не делай. Напиши пользователю: «Часть готова. Проверь сайт, потом сам сделай коммит:
> `git add .` → `git commit -m "stats page and menu"` → `git push`. Напиши «дальше», когда будешь готов».
> **Git-команды сам не выполняй.**

---

## Часть 10 — README и сдача

1. `pip freeze > requirements.txt`
2. Проверь, что `.env` **нет** в `git status`.
3. Помоги пользователю заполнить `README.md`: название и 2–3 предложения о проекте; запуск по шагам (`python -m venv .venv`, `pip install -r requirements.txt`, создать `.env` по `.env.example`, `migrate`, `runserver`); логины тестовых пользователей (админ, преподаватель, студент); что сделано; что не сделано («Забыли пароль?», посещаемость, личные задачи, сертификат — в планах); где помогал AI.
4. Демо-данные пользователь вносит через сайт и админку.

**Проверка:** README на месте, `.env` нет в репозитории.

> ### ⛔ СТОП
> Остановись и ничего больше не делай. Напиши пользователю: «Часть готова. Проверь сайт, потом сам сделай коммит:
> `git add .` → `git commit -m "README"` → `git push`. Напиши «дальше», когда будешь готов».
> **Git-команды сам не выполняй.**

---

