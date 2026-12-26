# forms — инструменты Django для форм. Нужны для ModelForm и для сообщений об ошибках.
from django import forms
# Модель User: форма ниже строится по её полям.
from .models import User


# Форма редактирования профиля. ModelForm сама создаёт поля по модели и сама умеет сохранять в базу.
# Используется во views.py, в функции profile_edit.
class ProfileForm(forms.ModelForm):
    # Meta — настройки формы: с какой моделью она работает и какие поля показывает.
    class Meta:
        model = User
        # Только эти поля человек может менять сам.
        # Поля role здесь нет специально: иначе студент мог бы сделать себя администратором.
        fields = ['first_name', 'last_name', 'phone', 'avatar', 'bio']
        # Русские подписи к полям, их видно на странице.
        labels = {
            'first_name': 'Имя',
            'last_name': 'Фамилия',
            'phone': 'Телефон',
            'avatar': 'Аватар',
            'bio': 'О себе',
        }

    # Проверка телефона. Метод с именем clean_<поле> Django вызывает сам, когда мы пишем form.is_valid().
    def clean_phone(self):
        # cleaned_data — словарь с данными, которые уже прошли первую проверку формы.
        phone = self.cleaned_data.get('phone')
        # Телефон не обязателен, поэтому пустое значение сразу принимаем.
        if phone == '':
            return phone
        # Номер должен начинаться с +992 и состоять из 13 символов, например +992901234567.
        # ValidationError — ошибка проверки: форма не сохранится, а этот текст появится у поля.
        if not phone.startswith('+992') or len(phone) != 13:
            raise forms.ValidationError('Телефон в формате +992XXXXXXXXX')
        # Метод clean_ всегда должен вернуть значение, именно оно попадёт в базу.
        return phone
