# secrets — модуль Python для случайных чисел, которые трудно угадать. Нужен для кода из письма.
import secrets
# render собирает страницу из шаблона, redirect отправляет человека на другую страницу.
# get_object_or_404 ищет объект в базе, а если его нет, показывает страницу 404 (не найдено).
from django.shortcuts import render, redirect, get_object_or_404
# send_mail отправляет письмо. Используем в функции send_code.
from django.core.mail import send_mail
# authenticate проверяет логин и пароль, login запоминает человека как вошедшего, logout делает выход.
from django.contrib.auth import login, logout, authenticate
# login_required — защита страницы: пускает только тех, кто вошёл. Ставим над функциями профиля.
from django.contrib.auth.decorators import login_required
# Наши таблицы: пользователи и коды из писем.
from .models import User, EmailCode
# Форма редактирования профиля, нужна в функции profile_edit.
from .forms import ProfileForm


# Вспомогательная функция: создаёт код и отправляет его на почту.
# user — кому отправить, purpose — для чего код (у нас 'verify', подтверждение почты).
# Её вызывают register и resend_code, поэтому код отправки написан один раз.
def send_code(user, purpose):
    # Удаляем старые коды этого человека, чтобы работал только последний.
    EmailCode.objects.filter(user=user, purpose=purpose).delete()
    # randbelow(900000) даёт число от 0 до 899999. Прибавляем 100000 и всегда получаем ровно 6 цифр.
    # str превращает число в строку, потому что поле code в модели строковое.
    code = str(secrets.randbelow(900000) + 100000)
    # Сохраняем код в базу, чтобы потом сравнить с тем, что введёт человек.
    EmailCode.objects.create(user=user, code=code, purpose=purpose)
    # Отправляем письмо: тема, текст, отправитель, список получателей.
    # None вместо отправителя значит «взять адрес из настроек» (DEFAULT_FROM_EMAIL в settings.py).
    send_mail('Код AcademyOS', f'Ваш код: {code}', None, [user.email])


# Страница регистрации, адрес /register/.
# request — запрос из браузера: в нём и данные формы, и сведения о том, кто зашёл.
def register(request):
    # Текст ошибки для страницы. Пока он пустой, ошибки нет.
    error = ''

    # GET — человек просто открыл страницу, POST — нажал кнопку и отправил форму.
    # Данные обрабатываем только при POST.
    if request.method == 'POST':
        # request.POST — данные из формы. Имена в кавычках совпадают с name="..." у полей в register.html.
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        # Проверяем данные по очереди и останавливаемся на первой ошибке.
        # .exists() отвечает True или False: есть ли в базе такая запись.
        # .isdigit() даёт True, если в строке только цифры, например '12345678'.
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
        # Сюда попадаем, только если ошибок нет.
        else:
            # create_user создаёт пользователя и сохраняет пароль в виде хеша, а не открытым текстом.
            # is_active=False — войти пока нельзя, сначала нужно подтвердить почту.
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                is_active=False,
            )
            # Отправляем код и переводим человека на страницу ввода кода.
            # user.pk — номер пользователя в базе, он попадёт в адрес, например /verify-code/5/.
            send_code(user, 'verify')
            return redirect('verify-code', user.pk)

    # Показываем страницу с формой: при первом открытии или если была ошибка.
    # В словаре передаём error, чтобы шаблон мог его вывести.
    return render(request, 'accounts/register.html', {'error': error})


# Страница ввода кода из письма.
# pk приходит из адреса: в /verify-code/5/ это 5, номер пользователя.
def verify_code(request, pk):
    # Находим пользователя по номеру. Если такого нет, откроется страница 404.
    user = get_object_or_404(User, pk=pk)
    error = ''

    # Человек ввёл код и нажал «Подтвердить».
    if request.method == 'POST':
        # Берём введённый код и ищем в базе такой же код именно этого пользователя.
        # found будет True, если код совпал.
        code = request.POST.get('code')
        found = EmailCode.objects.filter(user=user, purpose='verify', code=code).exists()

        # Код верный: включаем аккаунт, сохраняем, сразу входим и открываем главную.
        # user.save() обязателен: без него изменение не попадёт в базу.
        if found:
            user.is_active = True
            user.save()
            login(request, user)
            return redirect('home')
        # Код неверный: остаёмся на этой странице и показываем ошибку.
        else:
            error = 'Неверный код'

    # В шаблоне пользователь называется person, а не user.
    # Имя user там уже занято: Django кладёт в него того, кто вошёл на сайт.
    return render(request, 'accounts/verify_code.html', {'person': user, 'error': error})


# Отправляет новый код, если письмо не пришло. Ссылка на неё есть на странице ввода кода.
# pk — номер пользователя из адреса. После отправки возвращаем человека на ввод кода.
def resend_code(request, pk):
    user = get_object_or_404(User, pk=pk)
    send_code(user, 'verify')
    return redirect('verify-code', user.pk)


# Страница входа, адрес /login/.
# Названа login_view, потому что имя login уже занято функцией Django из импорта.
def login_view(request):
    error = ''

    # Человек заполнил форму и нажал «Войти».
    if request.method == 'POST':
        # Берём из формы логин (или почту) и пароль.
        login_text = request.POST.get('login')
        password = request.POST.get('password')
        # authenticate передаёт данные в наш класс EmailOrUsername из backends.py.
        # Вернётся пользователь, если всё верно, или None, если нет.
        user = authenticate(request, username=login_text, password=password)

        # Пользователь найден: login запоминает его в сессии, и сайт узнаёт его на каждой странице.
        if user:
            login(request, user)
            return redirect('home')
        # Не говорим, что именно неверно, чтобы чужой человек не мог узнать, есть ли такая почта на сайте.
        else:
            error = 'Неверная почта/логин или пароль'

    # Показываем форму входа, а если была ошибка, то вместе с ней.
    return render(request, 'accounts/login.html', {'error': error})


# Выход с сайта. Срабатывает только при POST, то есть по кнопке «Выход» в меню.
# Так безопаснее: простая ссылка на чужом сайте не сможет разлогинить человека.
def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('home')


# Страница своего профиля.
# @login_required не пускает гостей: их отправит на страницу входа (LOGIN_URL в settings.py).
# Данные не передаём: в любом шаблоне уже есть user, тот, кто вошёл на сайт.
@login_required
def profile(request):
    return render(request, 'accounts/profile.html')


# Редактирование своего профиля.
# request.user — тот, кто вошёл, поэтому изменить можно только себя, а не чужой профиль.
@login_required
def profile_edit(request):
    # Человек нажал «Сохранить».
    if request.method == 'POST':
        # request.POST — текст из полей, request.FILES — загруженные файлы, здесь это аватар.
        # instance=request.user значит «измени этого пользователя», без него форма создавала бы нового.
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        # is_valid() запускает все проверки, в том числе clean_phone из forms.py.
        # Если всё верно, сохраняем в базу и возвращаемся в профиль.
        if form.is_valid():
            form.save()
            return redirect('profile')
    # Человек только открыл страницу: показываем форму, уже заполненную его данными.
    else:
        form = ProfileForm(instance=request.user)

    # Сюда попадаем при открытии страницы или при ошибке в форме.
    # Во втором случае форма сама покажет текст ошибки рядом с полем.
    return render(request, 'accounts/profile_edit.html', {'form': form})
