# admin — модуль админки Django. Через него подключаем свои таблицы к странице /admin/.
from django.contrib import admin
# UserAdmin — готовая страница админки для пользователей, она умеет правильно хранить пароли.
# Ниже берём её за основу и добавляем свои поля.
from django.contrib.auth.admin import UserAdmin
# Наши модели из файла models.py этого же приложения (точка значит «эта же папка»).
# Их мы и показываем в админке.
from .models import User, EmailCode


# Настройка страницы пользователей в админке.
# Всё стандартное берём от UserAdmin и дописываем то, чего там нет.
class CustomUserAdmin(UserAdmin):
    # Какие столбцы видны в списке пользователей.
    list_display = ['username', 'email', 'role']
    # Фильтр сбоку: можно показать, например, только преподавателей.
    list_filter = ['role']
    # fieldsets — блоки полей на странице одного пользователя.
    # К стандартным блокам прибавляем свой блок «Профиль», чтобы в админке можно было менять роль.
    fieldsets = UserAdmin.fieldsets + (
        ('Профиль', {'fields': ('role', 'phone', 'bio', 'avatar')}),
    )


# Подключаем модель User к админке с нашими настройками.
# Без этой строки раздела «Пользователи» в /admin/ не было бы.
admin.site.register(User, CustomUserAdmin)


# Подключаем к админке таблицу кодов. @admin.register делает то же, что admin.site.register выше.
# Это другой способ записи: пишем его прямо над классом.
@admin.register(EmailCode)
class EmailCodeAdmin(admin.ModelAdmin):
    # Столбцы в списке: чей код, сам код, для чего он и когда создан.
    list_display = ['user', 'code', 'purpose', 'created_at']
