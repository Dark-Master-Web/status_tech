from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login, authenticate, logout
from django.utils import timezone
from django.db import models, transaction
from .models import Polygon, VehicleType, Vehicle, Work, Battery, VehicleBatterySlot, CustomUser, RegistrationRequest
from .forms import WorkForm, WorkStatusForm, BatteryForm, BatteryInstallForm, CustomUserCreationForm, UserProfileForm


def driver_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f'{reverse("login")}?next={request.path}')
        if not request.user.is_approved and not request.user.is_staff:
            return redirect('pending_approval')
        if request.user.role not in ['driver', 'mechanic', 'electrician', 'manager'] and not request.user.is_staff:
            messages.error(request, 'У вас нет прав для доступа к этой странице.')
            return redirect('index')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def mechanic_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f'{reverse("login")}?next={request.path}')
        if not request.user.is_approved and not request.user.is_staff:
            return redirect('pending_approval')
        if request.user.role not in ['mechanic', 'electrician', 'manager'] and not request.user.is_staff:
            messages.error(request, 'У вас нет прав для доступа к этой странице.')
            return redirect('index')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def electrician_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f'{reverse("login")}?next={request.path}')
        if not request.user.is_approved and not request.user.is_staff:
            return redirect('pending_approval')
        if request.user.role not in ['electrician', 'manager'] and not request.user.is_staff:
            messages.error(request, 'У вас нет прав для доступа к этой странице.')
            return redirect('index')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def manager_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f'{reverse("login")}?next={request.path}')
        if not request.user.is_approved and not request.user.is_staff:
            return redirect('pending_approval')
        if request.user.role != 'manager' and not request.user.is_staff:
            messages.error(request, 'У вас нет прав для доступа к этой странице.')
            return redirect('index')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def register(request):
    """
    Регистрация нового пользователя.
    """
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    user = form.save()
                    messages.success(request, 'Регистрация успешна! Свяжитесь с администратором для активации аккаунта.')
                    return redirect('login')
            except Exception as e:
                messages.error(request, f'Ошибка при регистрации: {str(e)}')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = CustomUserCreationForm()

    return render(request, 'portal/register.html', {'form': form})


def custom_login(request):
    """
    Кастомная страница входа в систему.
    """
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_approved:
                login(request, user)
                next_url = request.GET.get('next', 'dashboard')
                return redirect(next_url)
            else:
                messages.error(request, 'Ваш аккаунт ожидает подтверждения администратором.')
        else:
            messages.error(request, 'Неверные имя пользователя или пароль.')

    return render(request, 'portal/login.html')


def custom_logout(request):
    """
    Выход из системы.
    """
    logout(request)
    messages.info(request, 'Вы успешно вышли из системы.')
    return redirect('login')

# отключение ДАШБОРД
# @login_required
# def dashboard(request):
#     """
#     Главная панель управления после входа.
#     """
#     if not request.user.is_approved:
#         return render(request, 'portal/pending_approval.html')
#
#     context = {'user': request.user}
#
#     context['total_vehicles'] = Vehicle.objects.count()
#     context['active_vehicles'] = Vehicle.objects.filter(status='active').count()
#     context['pending_works_count'] = Work.objects.filter(status='pending').count()
#     context['total_batteries'] = Battery.objects.count()
#
#     return render(request, 'portal/dashboard.html', context)


@login_required
def pending_approval(request):
    """
    Страница ожидания подтверждения аккаунта.
    """
    if request.user.is_approved:
        return redirect('index')
    return render(request, 'portal/pending_approval.html')


@login_required
def profile(request):
    """
    Страница профиля пользователя.
    """
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль успешно обновлен!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=request.user)

    return render(request, 'portal/profile.html', {'form': form})


# @staff_member_required
def admin_approval_requests(request):
    """
    Админская страница для управления заявками на регистрацию.
    """
    pending_requests = RegistrationRequest.objects.filter(is_processed=False).select_related('user')
    processed_requests = RegistrationRequest.objects.filter(is_processed=True).select_related('user')[:20]

    context = {
        'pending_requests': pending_requests,
        'processed_requests': processed_requests,
    }
    return render(request, 'portal/admin_approval.html', context)


@staff_member_required
def approve_user(request, user_id):
    """
    Подтверждение пользователя администратором.
    """
    user = get_object_or_404(CustomUser, id=user_id)
    reg_request = get_object_or_404(RegistrationRequest, user=user, is_processed=False)

    if request.method == 'POST':
        user.is_approved = True
        user.role = reg_request.requested_role
        user.save()

        reg_request.is_processed = True
        reg_request.processed_at = timezone.now()
        reg_request.save()

        messages.success(request, f'Пользователь {user.username} подтвержден с ролью {user.get_role_display()}')
        return redirect('admin_approval_requests')

    context = {
        'user': user,
        'reg_request': reg_request,
    }
    return render(request, 'portal/confirm_approval.html', context)


@staff_member_required
def reject_user(request, user_id):
    """
    Отклонение заявки на регистрацию.
    """
    user = get_object_or_404(CustomUser, id=user_id)
    reg_request = get_object_or_404(RegistrationRequest, user=user, is_processed=False)

    if request.method == 'POST':
        reg_request.is_processed = True
        reg_request.processed_at = timezone.now()
        reg_request.save()

        user.is_active = False
        user.save()

        messages.warning(request, f'Запрос пользователя {user.username} отклонен')
        return redirect('admin_approval_requests')

    context = {
        'user': user,
        'reg_request': reg_request,
    }
    return render(request, 'portal/confirm_rejection.html', context)


def index(request):
    """
    Главная страница - выбор полигона.
    """
    polygons = Polygon.objects.filter(is_active=True)
    return render(request, 'portal/index.html', {'polygons': polygons})


def polygon_detail(request, polygon_id):
    """
    Страница выбора типа техники для выбранного полигона.
    """
    polygon = get_object_or_404(Polygon, id=polygon_id, is_active=True)
    vehicle_types = VehicleType.objects.all()

    vehicle_types_with_count = []
    for vehicle_type in vehicle_types:
        count = Vehicle.objects.filter(polygon=polygon, vehicle_type=vehicle_type).count()
        vehicle_types_with_count.append({
            'type': vehicle_type,
            'count': count
        })

    context = {
        'polygon': polygon,
        'vehicle_types_with_count': vehicle_types_with_count,
    }
    return render(request, 'portal/polygon_detail.html', context)


@driver_required
def vehicle_list(request, polygon_id, vehicle_type_id):
    """
    Список техники определенного типа на выбранном полигоне.
    """
    polygon = get_object_or_404(Polygon, id=polygon_id, is_active=True)
    vehicle_type = get_object_or_404(VehicleType, id=vehicle_type_id)

    vehicles = Vehicle.objects.filter(
        polygon=polygon,
        vehicle_type=vehicle_type
    ).select_related('day_driver', 'night_driver', 'vehicle_type')

    context = {
        'polygon': polygon,
        'vehicle_type': vehicle_type,
        'vehicles': vehicles,
    }
    return render(request, 'portal/vehicle_list.html', context)


@driver_required
def vehicle_detail(request, vehicle_id):
    """
    Детальная страница техники с работами и историей АКБ.
    """
    vehicle = get_object_or_404(
        Vehicle.objects.select_related(
            'polygon', 'vehicle_type', 'day_driver', 'night_driver'
        ),
        id=vehicle_id
    )

    pending_works = Work.objects.filter(vehicle=vehicle, status='pending').select_related('work_category')
    completed_works = Work.objects.filter(vehicle=vehicle, status='completed').select_related('work_category')
    archived_works = Work.objects.filter(vehicle=vehicle, status='archived').select_related('work_category')

    battery_slots = VehicleBatterySlot.objects.filter(vehicle=vehicle).select_related('battery').order_by('slot_number')

    battery_history = Battery.objects.filter(
        models.Q(vehiclebatteryslot__vehicle=vehicle) |
        models.Q(vehicle=vehicle)
    ).distinct().order_by('-installation_date')

    available_batteries = Battery.objects.filter(
        models.Q(status='in_storage') |
        models.Q(status='in_storage_linked', vehicle=vehicle)
    ).exclude(
        status='on_vehicle'
    ).order_by('status', 'serial_number')

    context = {
        'vehicle': vehicle,
        'pending_works': pending_works,
        'completed_works': completed_works,
        'archived_works': archived_works,
        'battery_slots': battery_slots,
        'battery_history': battery_history,
        'available_batteries': available_batteries,
    }
    return render(request, 'portal/vehicle_detail.html', context)


@mechanic_required
def add_work(request, vehicle_id):
    """
    Добавление новой работы для техники.
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)

    if request.method == 'POST':
        form = WorkForm(request.POST)
        if form.is_valid():
            work = form.save(commit=False)
            work.vehicle = vehicle
            work.created_by = request.user
            work.save()

            messages.success(request, f'Работа "{work.title}" успешно добавлена!')
            return redirect('vehicle_detail', vehicle_id=vehicle.id)
    else:
        form = WorkForm()

    context = {
        'vehicle': vehicle,
        'form': form,
    }
    return render(request, 'portal/add_work.html', context)


@mechanic_required
def update_work_status(request, work_id):
    """
    Обновление статуса работы.
    """
    work = get_object_or_404(Work, id=work_id)

    if request.method == 'POST':
        form = WorkStatusForm(request.POST, instance=work)
        if form.is_valid():
            updated_work = form.save()

            if updated_work.status == 'completed':
                messages.success(request, f'Работа "{updated_work.title}" отмечена как выполненная!')
            elif updated_work.status == 'archived':
                messages.success(request, f'Работа "{updated_work.title}" перемещена в архив!')
            else:
                messages.success(request, f'Статус работы "{updated_work.title}" обновлен!')

            return redirect('vehicle_detail', vehicle_id=work.vehicle.id)
    else:
        form = WorkStatusForm(instance=work)

    context = {
        'work': work,
        'form': form,
    }
    return render(request, 'portal/update_work_status.html', context)


@mechanic_required
def complete_work(request, work_id):
    """
    Быстрое завершение работы (одним кликом).
    """
    work = get_object_or_404(Work, id=work_id)

    if work.status != 'completed':
        work.status = 'completed'
        work.completed_at = timezone.now()
        work.save()
        messages.success(request, f'Работа "{work.title}" отмечена как выполненная!')
    else:
        messages.warning(request, f'Работа "{work.title}" уже была выполнена!')

    return redirect('vehicle_detail', vehicle_id=work.vehicle.id)


@login_required
def work_list(request):
    """
    Список всех работ.
    """
    works = Work.objects.select_related('vehicle', 'work_category').all()

    status_filter = request.GET.get('status')
    if status_filter:
        works = works.filter(status=status_filter)

    context = {
        'works': works,
        'status_filter': status_filter,
    }
    return render(request, 'portal/work_list.html', context)


@driver_required
def battery_list(request, polygon_id=None):
    """
    Страница учета АКБ на полигоне.
    """
    batteries = Battery.objects.select_related('vehicle', 'vehicle__polygon').all()

    if polygon_id:
        polygon = get_object_or_404(Polygon, id=polygon_id)
        batteries = batteries.filter(vehicle__polygon=polygon)
        current_polygon = polygon
    else:
        current_polygon = None

    batteries_on_vehicles = batteries.filter(status='on_vehicle')
    batteries_in_storage = batteries.filter(status='in_storage')
    batteries_linked = batteries.filter(status='in_storage_linked')

    context = {
        'batteries_on_vehicles': batteries_on_vehicles,
        'batteries_in_storage': batteries_in_storage,
        'batteries_linked': batteries_linked,
        'current_polygon': current_polygon,
        'polygons': Polygon.objects.filter(is_active=True),
    }
    return render(request, 'portal/battery_list.html', context)


@electrician_required
def add_battery(request):
    """
    Добавление нового АКБ.
    """
    if request.method == 'POST':
        form = BatteryForm(request.POST)
        if form.is_valid():
            battery = form.save()
            messages.success(request, f'АКБ {battery.serial_number} успешно добавлен!')
            return redirect('battery_list')
    else:
        form = BatteryForm()

    context = {
        'form': form,
    }
    return render(request, 'portal/add_battery.html', context)


@electrician_required
def install_battery(request, vehicle_id):
    """
    Установка АКБ на технику.
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)

    if request.method == 'POST':
        form = BatteryInstallForm(request.POST)
        if form.is_valid():
            battery = form.cleaned_data['battery']

            current_battery = Battery.objects.filter(vehicle=vehicle, status='on_vehicle').first()
            if current_battery:
                current_battery.status = 'in_storage_linked'
                current_battery.installation_date = None
                current_battery.save()

            battery.vehicle = vehicle
            battery.status = 'on_vehicle'
            battery.installation_date = timezone.now().date()
            battery.save()

            messages.success(request, f'АКБ {battery.serial_number} установлен на {vehicle.name}!')
            return redirect('vehicle_detail', vehicle_id=vehicle.id)
    else:
        form = BatteryInstallForm()

    context = {
        'vehicle': vehicle,
        'form': form,
    }
    return render(request, 'portal/install_battery.html', context)


@electrician_required
def remove_battery(request, battery_id):
    """
    Снятие АКБ с техники.
    """
    battery = get_object_or_404(Battery, id=battery_id)
    vehicle = battery.vehicle

    if battery.status == 'on_vehicle':
        battery.status = 'in_storage_linked'
        battery.installation_date = None
        battery.save()
        messages.success(request, f'АКБ {battery.serial_number} снят с {vehicle.name}!')
    else:
        messages.warning(request, 'Этот АКБ не установлен на технике!')

    return redirect('vehicle_detail', vehicle_id=vehicle.id)


@electrician_required
def edit_battery(request, battery_id):
    """
    Редактирование АКБ.
    """
    battery = get_object_or_404(Battery, id=battery_id)

    if request.method == 'POST':
        form = BatteryForm(request.POST, instance=battery)
        if form.is_valid():
            form.save()
            messages.success(request, f'АКБ {battery.serial_number} успешно обновлен!')
            return redirect('battery_list')
    else:
        form = BatteryForm(instance=battery)

    context = {
        'battery': battery,
        'form': form,
    }
    return render(request, 'portal/edit_battery.html', context)


@electrician_required
def install_battery_quick(request, vehicle_id):
    """
    Быстрая установка АКБ на технику из карточки техники
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)

    if request.method == 'POST':
        battery_id = request.POST.get('battery_id')
        slot_number = request.POST.get('slot_number', 1)

        if battery_id:
            try:
                battery = Battery.objects.get(id=battery_id)
                slot = VehicleBatterySlot.objects.get(vehicle=vehicle, slot_number=slot_number)
                slot.install_battery(battery)

                messages.success(request,
                                 f'АКБ {battery.serial_number} установлен в {slot.get_slot_number_display()} на {vehicle.name}!')

            except Battery.DoesNotExist:
                messages.error(request, 'Выбранный АКБ не найден!')
            except VehicleBatterySlot.DoesNotExist:
                messages.error(request, f'Слот АКБ-{slot_number} не найден для этой техники!')
        else:
            messages.error(request, 'Не выбран АКБ для установки!')

    return redirect('vehicle_detail', vehicle_id=vehicle.id)


@electrician_required
def remove_battery_quick(request, vehicle_id):
    """
    Быстрое снятие АКБ с техники из карточки техники
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)
    slot_number = request.POST.get('slot_number', 1)

    try:
        slot = VehicleBatterySlot.objects.get(vehicle=vehicle, slot_number=slot_number)

        if slot.battery:
            battery = slot.battery
            slot.remove_battery()
            messages.success(request,
                             f'АКБ {battery.serial_number} снят с {slot.get_slot_number_display()} на {vehicle.name}!')
        else:
            messages.warning(request, f'В {slot.get_slot_number_display()} не установлен АКБ!')

    except VehicleBatterySlot.DoesNotExist:
        messages.error(request, f'Слот АКБ-{slot_number} не найден для этой техники!')

    return redirect('vehicle_detail', vehicle_id=vehicle.id)


@electrician_required
def install_battery_to_slot(request, vehicle_id, slot_number):
    """
    Установка АКБ в конкретный слот
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)
    slot = get_object_or_404(VehicleBatterySlot, vehicle=vehicle, slot_number=slot_number)

    if request.method == 'POST':
        battery_id = request.POST.get('battery_id')

        if battery_id:
            try:
                battery = Battery.objects.get(id=battery_id)
                slot.install_battery(battery)
                messages.success(request, f'АКБ {battery.serial_number} установлен в {slot.get_slot_number_display()}!')
            except Battery.DoesNotExist:
                messages.error(request, 'Выбранный АКБ не найден!')
        else:
            messages.error(request, 'Не выбран АКБ для установки!')

    return redirect('vehicle_detail', vehicle_id=vehicle.id)


@electrician_required
def remove_battery_from_slot(request, vehicle_id, slot_number):
    """
    Снятие АКБ с конкретного слота
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)
    slot = get_object_or_404(VehicleBatterySlot, vehicle=vehicle, slot_number=slot_number)

    if slot.battery:
        battery = slot.battery
        slot.remove_battery()
        messages.success(request, f'АКБ {battery.serial_number} снят с {slot.get_slot_number_display()}!')
    else:
        messages.warning(request, f'В {slot.get_slot_number_display()} не установлен АКБ!')

    return redirect('vehicle_detail', vehicle_id=vehicle.id)


@electrician_required
def battery_create(request):
    """
    Создание новой батареи.
    """
    if request.method == 'POST':
        form = BatteryForm(request.POST)
        if form.is_valid():
            battery = form.save()
            messages.success(request, f'АКБ {battery.serial_number} успешно создан!')
            return redirect('battery_list')
    else:
        form = BatteryForm()

    return render(request, 'portal/battery_form.html', {'form': form})


@login_required
def battery_detail(request, pk):
    """
    Детальная страница батареи.
    """
    battery = get_object_or_404(Battery, pk=pk)
    return render(request, 'portal/battery_detail.html', {'battery': battery})


@electrician_required
def battery_edit(request, pk):
    """
    Редактирование батареи.
    """
    battery = get_object_or_404(Battery, pk=pk)
    if request.method == 'POST':
        form = BatteryForm(request.POST, instance=battery)
        if form.is_valid():
            form.save()
            messages.success(request, f'АКБ {battery.serial_number} успешно обновлен!')
            return redirect('battery_detail', pk=battery.pk)
    else:
        form = BatteryForm(instance=battery)
    return render(request, 'portal/battery_form.html', {'form': form})


@mechanic_required
def work_create(request):
    """
    Создание новой работы.
    """
    if request.method == 'POST':
        form = WorkForm(request.POST)
        if form.is_valid():
            work = form.save(commit=False)
            work.created_by = request.user
            work.save()
            messages.success(request, 'Работа успешно создана!')
            return redirect('work_list')
    else:
        form = WorkForm()
    return render(request, 'portal/work_form.html', {'form': form})