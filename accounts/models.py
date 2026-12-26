# models — инструменты Django для описания таблиц базы данных.
# Используем в этом файле для всех полей: CharField, EmailField и других.
from django.db import models
# AbstractUser — готовый пользователь Django: логин, пароль, имя, фамилия.
# Берём его за основу для своей модели User, чтобы не писать всё с нуля.
from django.contrib.auth.models import AbstractUser


# Модель User — это таблица пользователей сайта, один объект = один человек.
# Логин и пароль достались от AbstractUser, а мы добавляем роль, телефон, аватар и «о себе».
# Django знает про эту модель из строки AUTH_USER_MODEL = 'accounts.User' в settings.py.
class User(AbstractUser):
    # Список возможных ролей. Первое слово хранится в базе, второе видит человек.
    # Например, в базе лежит 'student', а на странице написано «Студент».
    ROLE_CHOICES = [
        ('student', 'Студент'),
        ('teacher', 'Преподаватель'),
        ('admin', 'Администрация'),
    ]
    # Почта пользователя. unique=True значит, что двух одинаковых адресов в базе быть не может.
    # Это важно, потому что по почте можно войти на сайт.
    email = models.EmailField(unique=True)
    # Роль пользователя, choices разрешает выбрать в формах только значение из списка выше.
    # default='student' — каждый новый человек после регистрации становится студентом.
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    # Телефон — обычная строка, потому что в ней есть знак «+».
    # blank=True разрешает оставить поле в форме пустым.
    phone = models.CharField(max_length=20, blank=True)
    # «О себе» — длинный текст без ограничения длины. Заполнять не обязательно (blank=True).
    bio = models.TextField(blank=True)
    # Аватар. Сама картинка лежит в папке media/avatars/, а в базе хранится только путь к ней.
    # Для ImageField нужна библиотека Pillow: она проверяет, что файл действительно картинка.
    avatar = models.ImageField(upload_to='avatars/', blank=True)

    # __str__ решает, каким текстом показать объект, например в админке.
    # Без него было бы «User object (1)», а с ним видно логин.
    def __str__(self):
        return self.username


# Модель EmailCode хранит коды, которые мы отправляем на почту.
# Когда человек вводит код на сайте, мы ищем его в этой таблице и сравниваем.
class EmailCode(models.Model):
    # Для чего нужен код: подтвердить почту или сбросить пароль.
    # Сейчас сайт использует только 'verify', а 'reset' оставлен для будущей функции «Забыли пароль?».
    PURPOSE_CHOICES = [
        ('verify', 'Подтверждение почты'),
        ('reset', 'Сброс пароля'),
    ]
    # ForeignKey — связь с другой таблицей: чей это код. У одного пользователя может быть много кодов.
    # on_delete=CASCADE значит: удалили пользователя — удалились и его коды.
    # related_name='codes' даёт обратный доступ: user.codes.all() вернёт все коды человека.
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='codes')
    # Сам код из 6 цифр, например '482913'. Хранится как строка, потому что считать с ним ничего не нужно.
    code = models.CharField(max_length=6)
    # Когда код создан. auto_now_add=True сам ставит дату и время один раз, при создании.
    # Есть ещё похожий auto_now: он обновляет время при каждом сохранении.
    created_at = models.DateTimeField(auto_now_add=True)
    # Назначение кода, одно из значений PURPOSE_CHOICES.
    purpose = models.CharField(max_length=10, choices=PURPOSE_CHOICES)

    # Как код выглядит в админке, например: ali@mail.com -- 482913.
    # self.user.email — через связь переходим к пользователю и берём его почту.
    def __str__(self):
        return f'{self.user.email} -- {self.code}'
