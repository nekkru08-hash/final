# ModelBackend — стандартная проверка входа Django, она пускает только по логину.
# Берём её за основу и меняем так, чтобы можно было войти и по почте.
from django.contrib.auth.backends import ModelBackend
# Модель User нужна, чтобы искать пользователя в базе.
from .models import User


# Свой способ входа: по логину или по почте.
# Django узнаёт о нём из строки AUTHENTICATION_BACKENDS в settings.py.
class EmailOrUsername(ModelBackend):
    # Django сам вызывает этот метод, когда в коде пишут authenticate(...).
    # username — то, что человек ввёл в поле «Почта или логин», password — его пароль.
    def authenticate(self, request, username=None, password=None, **kwargs):
        # Если в тексте есть «@», считаем, что это почта, иначе это логин.
        # __iexact — точное совпадение, но без учёта больших и маленьких букв: ALI@mail.com = ali@mail.com.
        # .first() вернёт найденного пользователя или None, если никого нет.
        if '@' in username:
            user = User.objects.filter(email__iexact=username).first()
        else:
            user = User.objects.filter(username=username).first()
        # Пускаем, если выполнены три условия: человек найден, пароль верный, аккаунт активен.
        # check_password нужен потому, что в базе лежит не сам пароль, а его зашифрованный отпечаток (хеш).
        # is_active становится True после ввода кода из письма.
        if user and user.check_password(password) and user.is_active:
            return user
        # None значит «вход не удался». Тогда login_view покажет ошибку.
        return None
