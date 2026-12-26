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
