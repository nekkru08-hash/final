# AcademyOS

AcademyOS — сайт учебного центра на Django. Студенты выбирают курсы, подают заявки и сдают задания, преподаватели ведут занятия и проверяют работы, а администрация управляет курсами, группами и записями.

## Запуск

Нужен Python 3.12 или новее. Команды для Windows (Git Bash):

1. Создать и включить виртуальное окружение:

   ```bash
   python -m venv .venv
   source .venv/Scripts/activate
   ```

2. Установить библиотеки:

   ```bash
   pip install -r requirements.txt
   ```

3. Создать `.env` по образцу:

   ```bash
   cp .env.example .env
   ```

   Получить секретный ключ и вставить его в `.env` в одинарных кавычках: `SECRET_KEY='ключ'`

   ```bash
   python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
   ```

   `GMAIL_USER` и `APP_PASSWORD` (пароль приложения Google) нужны для отправки кодов на почту. Если оставить их пустыми, код подтверждения появится в терминале.

4. Подготовить базу и запустить сайт:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

Сайт: http://127.0.0.1:8000/, админка: http://127.0.0.1:8000/admin/

## Тестовые пользователи

| Роль | Логин | Пароль |
|---|---|---|
| Администрация |  |  |
| Преподаватель |  |  |
| Студент |  |  |

## Что сделано

- Регистрация с кодом на почту, вход по логину или почте, профиль с аватаром
- Три роли: студент, преподаватель, администрация
- Каталог курсов: поиск, фильтры, сортировка
- Создание, изменение и удаление курсов, создание и изменение групп
- Запись на курс, зачисление в группу с учётом свободных мест, завершение курса с итоговым баллом
- Учёт оплат через админку, долг виден студенту
- Занятия с файлами и ссылками, задания со сроком сдачи
- Сдача работ, проверка, возврат на доработку, отметка об опоздании
- Статистика по курсам, записям и преподавателям

## Модели

- `accounts`: User, EmailCode
- `courses`: Course, StudyGroup, Enrollment, Payment
- `study`: Lesson, Assignment, Submission

## Что не сделано (в планах)

- «Забыли пароль?»
- Посещаемость
- Личные задачи
- Сертификат об окончании курса

## Где помогал AI

Проект собран по частям с помощью Claude Code по готовой инструкции: AI создавал файлы с кодом, запускал миграции и проверял работу страниц, а также помог написать этот README.















🗺 Маршрут

Остановка 1. Настройки (10 мин)

server/settings.py → .env, INSTALLED_APPS, AUTH_USER_MODEL, AUTHENTICATION_BACKENDS, MEDIA, почта
server/urls.py → как запрос попадает в приложения
❓ Почему секреты в .env? Зачем AUTH_USER_MODEL?

Остановка 2. Модели — фундамент (30 мин)
Читай в порядке цепочки:

accounts/models.py → User, EmailCode
courses/models.py → Course → StudyGroup → Enrollment → Payment
study/models.py → Lesson → Assignment → Submission

На каждом ForeignKey спроси себя: «у одного чего — много этого?» и «какой related_name, то есть обратная дорога?»

❓ Что делают places_left(), paid_total(), debt(), is_late()?

Остановка 3. Админка (5 мин)

3 файла admin.py → list_display, list_filter, search_fields, UserAdmin + fieldsets
❓ Почему list_filter по статусу, а не по цене?

Остановка 4. История «Регистрация» (20 мин)
Иди по пути запроса: accounts/urls.py → views.py (send_code → register → verify_code → resend_code) → шаблоны register.html, verify_code.html

❓ Почему create_user? Зачем is_active=False? Почему person, а не user?

Остановка 5. История «Вход» (15 мин)
backends.py → login_view → logout_view → login.html → кнопка «Выход» в base.html

❓ Что делает backend? Почему выход только через POST?

Остановка 6. История «Профиль» (10 мин)
accounts/forms.py (ProfileForm, clean_phone) → profile, profile_edit → шаблоны

❓ Что такое instance=request.user? Зачем request.FILES и enctype?

Остановка 7. История «Курсы» (30 мин) — самое важное для защиты
courses/forms.py (CourseForm) → is_admin → course_list (фильтры, сортировка, aggregate) → course_detail (select_related, Avg) → course_create, course_update, course_delete, course_open → шаблоны course_list.html, course_detail.html, form.html

❓ Чем aggregate отличается от annotate? Что такое N+1? Почему фильтр — это GET-форма?

Остановка 8. История «Группы» (10 мин)
GroupForm (clean_end_date, limit_choices_to в модели) → group_create, group_update

❓ Как в списке остаются только преподаватели?

Остановка 9. История «Запись на курс» (25 мин)
enroll → my_study → enrollment_cancel → enrollment_list → enrollment_approve → enrollment_reject → enrollment_finish → 5 шаблонов

Нарисуй себе путь статусов: Заявка → Учится → Завершил / Отменена
❓ Как сайт не даёт зачислить больше, чем есть мест? Почему проверка во view, а не только скрыта кнопка?

Остановка 10. История «Учёба» (30 мин)
study/forms.py → помощники is_teacher_of, is_student_of → my_groups → group_detail → lesson_create (commit=False) → lesson_detail → assignment_create → assignment_detail → submit → check_list → grade → 5 шаблонов

Путь работы: Сдал → На доработку → Пересдал → Принято
❓ Зачем commit=False? Как работает пересдача через instance=my_submission? Почему чужой преподаватель получает 404?

Остановка 11. Статистика и меню (10 мин)
stats → stats.html → финальный base.html (меню по ролям)

❓ Где здесь aggregate, а где annotate?

Итого ~3,5 часа. После каждой остановки закрой файл и вслух объясни своими словами, что там происходит, — как будто учителю. Не получилось — открой и перечитай комментарии.

После маршрута — тренировка для защиты:

Новое поле: добавить в Course поле level → makemigrations / migrate → в fields у CourseForm → показать в шаблоне
Новый фильтр: в каталоге «только курсы со свободными местами» или «цена до 300» → request.GET.get → .filter() → поле в форме