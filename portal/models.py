from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.db.models.signals import pre_delete, pre_save
from django.dispatch import receiver


class CustomUser(AbstractUser):
    """
    Кастомная модель пользователя с ролевой системой.
    """
    ROLE_CHOICES = [
        ('driver', 'Водитель'),
        ('mechanic', 'Механик'),
        ('electrician', 'Электрик'),
        ('manager', 'Менеджер'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='driver',
        verbose_name='Роль'
    )
    is_approved = models.BooleanField(
        default=False,
        verbose_name='Аккаунт подтвержден'
    )
    phone_number = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name='Телефон'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['username']

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def is_driver(self):
        return self.role == 'driver'

    @property
    def is_mechanic(self):
        return self.role == 'mechanic'

    @property
    def is_electrician(self):
        return self.role == 'electrician'

    @property
    def is_manager(self):
        return self.role == 'manager'


class RegistrationRequest(models.Model):
    """
    Модель для хранения заявок на регистрацию.
    """
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        verbose_name='Пользователь'
    )
    requested_role = models.CharField(
        max_length=20,
        choices=CustomUser.ROLE_CHOICES,
        verbose_name='Запрошенная роль'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания заявки'
    )
    is_processed = models.BooleanField(
        default=False,
        verbose_name='Заявка обработана'
    )
    processed_at = models.DateTimeField(
        verbose_name='Дата обработки',
        null=True,
        blank=True
    )

    class Meta:
        verbose_name = 'Заявка на регистрацию'
        verbose_name_plural = 'Заявки на регистрацию'
        ordering = ['-created_at']

    def __str__(self):
        return f"Запрос от {self.user.username} на роль {self.get_requested_role_display()}"

    def save(self, *args, **kwargs):
        """Автоматически устанавливаем processed_at при обработке заявки."""
        if self.is_processed and not self.processed_at:
            self.processed_at = timezone.now()
        super().save(*args, **kwargs)


class Polygon(models.Model):
    """
    Модель для хранения полигонов работ.
    Например: Пятилетка, 25-й полигон и т.д.
    """
    name = models.CharField(
        max_length=100,
        verbose_name='Название полигона',
        unique=True
    )
    description = models.TextField(
        verbose_name='Описание полигона',
        blank=True,
        null=True
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активный'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    class Meta:
        verbose_name = 'Полигон'
        verbose_name_plural = 'Полигоны'
        ordering = ['name']

    def __str__(self):
        return self.name


class VehicleType(models.Model):
    """
    Модель для типов техники.
    Например: Бульдозер, Погрузчик, Белаз, Грузовая техника, Легковая техника
    """
    name = models.CharField(
        max_length=50,
        verbose_name='Тип техники',
        unique=True
    )
    description = models.TextField(
        verbose_name='Описание типа',
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    class Meta:
        verbose_name = 'Тип техники'
        verbose_name_plural = 'Типы техники'
        ordering = ['name']

    def __str__(self):
        return self.name


class Driver(models.Model):
    """
    Модель для водителей.
    Упрощенная версия без привязки к User для большей гибкости.
    """
    SHIFT_CHOICES = [
        ('day', 'Дневной'),
        ('night', 'Ночной'),
        ('both', 'Дневной и ночной'),
    ]

    first_name = models.CharField(
        max_length=50,
        verbose_name='Имя'
    )
    last_name = models.CharField(
        max_length=50,
        verbose_name='Фамилия'
    )
    middle_name = models.CharField(
        max_length=50,
        verbose_name='Отчество',
        blank=True,
        null=True
    )
    phone_number = models.CharField(
        max_length=20,
        verbose_name='Номер телефона',
        blank=True,
        null=True
    )
    shift_type = models.CharField(
        max_length=10,
        choices=SHIFT_CHOICES,
        default='day',
        verbose_name='Тип смены'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активный'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    class Meta:
        verbose_name = 'Водитель'
        verbose_name_plural = 'Водители'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        """Возвращает полное ФИО водителя."""
        parts = [self.last_name, self.first_name]
        if self.middle_name:
            parts.append(self.middle_name)
        return " ".join(parts)


class Vehicle(models.Model):
    """
    Модель для техники.
    """
    STATUS_CHOICES = [
        ('active', 'В работе'),
        ('repair', 'На ремонте'),
        ('reserve', 'В резерве'),
        ('inactive', 'Неактивна'),
    ]

    name = models.CharField(
        max_length=100,
        verbose_name='Название техники'
    )
    polygon = models.ForeignKey(
        Polygon,
        on_delete=models.CASCADE,
        verbose_name='Полигон'
    )
    vehicle_type = models.ForeignKey(
        VehicleType,
        on_delete=models.CASCADE,
        verbose_name='Тип техники'
    )
    license_plate = models.CharField(
        max_length=20,
        verbose_name='Гос. номер',
        blank=True,
        null=True
    )
    day_driver = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        verbose_name='Дневной водитель',
        related_name='day_vehicles',
        blank=True,
        null=True
    )
    night_driver = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        verbose_name='Ночной водитель',
        related_name='night_vehicles',
        blank=True,
        null=True
    )
    battery_slots = models.PositiveSmallIntegerField(
        verbose_name='Количество слотов для АКБ',
        default=1,
        choices=[(1, '1 слот'), (2, '2 слота'), (3, '3 слота'), (4, '4 слота')]
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='active',
        verbose_name='Статус'
    )
    description = models.TextField(
        verbose_name='Описание',
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    class Meta:
        verbose_name = 'Техника'
        verbose_name_plural = 'Техника'
        ordering = ['name']
        unique_together = ['name', 'polygon']

    def __str__(self):
        return f"{self.name} ({self.polygon})"

    def save(self, *args, **kwargs):
        """При сохранении техники создаем необходимые слоты для АКБ."""
        is_new = self.pk is None
        super().save(*args, **kwargs)

        if is_new:
            # Создаем слоты для АКБ при создании новой техники
            for slot_number in range(1, self.battery_slots + 1):
                VehicleBatterySlot.objects.get_or_create(
                    vehicle=self,
                    slot_number=slot_number
                )

    @property
    def current_batteries(self):
        """Возвращает список установленных АКБ."""
        return self.vehiclebatteryslot_set.filter(battery__isnull=False).select_related('battery')

    @property
    def installed_batteries_count(self):
        """Возвращает количество установленных АКБ."""
        return self.vehiclebatteryslot_set.filter(battery__isnull=False).count()

    @property
    def empty_slots_count(self):
        """Возвращает количество свободных слотов."""
        return self.vehiclebatteryslot_set.filter(battery__isnull=True).count()

    @property
    def battery_slots_info(self):
        """Возвращает информацию о всех слотах."""
        slots = self.vehiclebatteryslot_set.all().select_related('battery')
        return [{
            'slot_number': slot.slot_number,
            'battery': slot.battery,
            'installed_at': slot.installed_at
        } for slot in slots]

    @property
    def pending_works_count(self):
        """Возвращает количество необходимых работ."""
        return self.work_set.filter(status='pending').count()

    @property
    def completed_works_count(self):
        """Возвращает количество выполненных работ."""
        return self.work_set.filter(status='completed').count()


class VehicleBatterySlot(models.Model):
    """
    Модель для связи АКБ со слотами техники.
    """
    SLOT_CHOICES = [
        (1, 'АКБ-1'),
        (2, 'АКБ-2'),
        (3, 'АКБ-3'),
        (4, 'АКБ-4'),
    ]

    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.CASCADE,
        verbose_name='Техника'
    )
    battery = models.ForeignKey(
        'Battery',
        on_delete=models.SET_NULL,
        verbose_name='Установленный АКБ',
        null=True,
        blank=True
    )
    slot_number = models.PositiveSmallIntegerField(
        choices=SLOT_CHOICES,
        verbose_name='Номер слота'
    )
    installed_at = models.DateTimeField(
        verbose_name='Дата установки',
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    class Meta:
        verbose_name = 'Слот для АКБ'
        verbose_name_plural = 'Слоты для АКБ'
        unique_together = ['vehicle', 'slot_number']
        ordering = ['vehicle', 'slot_number']

    def __str__(self):
        return f"{self.vehicle} - {self.get_slot_number_display()}"

    def install_battery(self, battery):
        """Установить АКБ в слот."""
        if self.battery:
            # Освобождаем предыдущий АКБ
            self.battery.status = 'in_storage'
            self.battery.vehicle = None
            self.battery.save()

        self.battery = battery
        self.installed_at = timezone.now()
        self.save()

        # Обновляем статус АКБ
        battery.status = 'on_vehicle'
        battery.vehicle = self.vehicle
        battery.installation_date = timezone.now().date()
        battery.save()

    def remove_battery(self):
        """Снять АКБ со слота."""
        if self.battery:
            battery = self.battery
            battery.status = 'in_storage_linked'
            battery.vehicle = None
            battery.installation_date = None
            battery.save()

            self.battery = None
            self.installed_at = None
            self.save()


class WorkCategory(models.Model):
    """
    Модель для категорий работ.
    Например: Электрооборудование, Механическая часть
    """
    name = models.CharField(
        max_length=100,
        verbose_name='Название категории'
    )
    description = models.TextField(
        verbose_name='Описание категории',
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    class Meta:
        verbose_name = 'Категория работ'
        verbose_name_plural = 'Категории работ'
        ordering = ['name']

    def __str__(self):
        return self.name


class Work(models.Model):
    """
    Модель для работ (выполненных и необходимых).
    """
    STATUS_CHOICES = [
        ('pending', 'Необходимая работа'),
        ('completed', 'Выполненная работа'),
        ('archived', 'В архиве'),
    ]

    title = models.CharField(
        max_length=200,
        verbose_name='Название работы'
    )
    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.CASCADE,
        verbose_name='Техника'
    )
    work_category = models.ForeignKey(
        WorkCategory,
        on_delete=models.CASCADE,
        verbose_name='Категория работ'
    )
    description = models.TextField(
        verbose_name='Описание работы',
        blank=True,
        null=True
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='Статус работы'
    )
    created_by = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        verbose_name='Кто создал',
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    completed_at = models.DateTimeField(
        verbose_name='Дата выполнения',
        null=True,
        blank=True
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    class Meta:
        verbose_name = 'Работа'
        verbose_name_plural = 'Работы'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.vehicle}"

    def save(self, *args, **kwargs):
        """Автоматически устанавливаем дату выполнения при завершении работы."""
        if self.status == 'completed' and not self.completed_at:
            self.completed_at = timezone.now()
        elif self.status != 'completed':
            self.completed_at = None
        super().save(*args, **kwargs)

    def mark_as_completed(self):
        """Отметить работу как выполненную."""
        self.status = 'completed'
        self.save()

    def move_to_archive(self):
        """Переместить работу в архив."""
        self.status = 'archived'
        self.save()

    @property
    def is_urgent(self):
        """Проверяет, является ли работа срочной (создана более 3 дней назад и не выполнена)."""
        if self.status == 'pending':
            return (timezone.now() - self.created_at).days >= 3
        return False


class Battery(models.Model):
    """
    Модель для АКБ (аккумуляторных батарей).
    """
    STATUS_CHOICES = [
        ('on_vehicle', 'На технике'),
        ('in_storage', 'На складе'),
        ('in_storage_linked', 'На хранении (привязан к технике)'),
    ]

    CONDITION_CHOICES = [
        ('new', 'Новый'),
        ('good', 'Хорошее'),
        ('normal', 'Нормальное'),
        ('weak', 'Слабый'),
        ('replace', 'Требует замены'),
        ('service', 'Требует обслуживания'),
    ]

    serial_number = models.CharField(
        max_length=100,
        verbose_name='Серийный номер',
        unique=True
    )
    capacity = models.IntegerField(
        verbose_name='Емкость (Ач)'
    )
    starting_current = models.IntegerField(
        verbose_name='Пусковой ток (А)'
    )
    voltage = models.IntegerField(
        verbose_name='Напряжение (В)',
        default=12
    )
    condition = models.CharField(
        max_length=10,
        choices=CONDITION_CHOICES,
        default='good',
        verbose_name='Состояние'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='in_storage',
        verbose_name='Статус размещения'
    )
    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.SET_NULL,
        verbose_name='Установлен на технике',
        null=True,
        blank=True
    )
    notes = models.TextField(
        verbose_name='Примечания',
        blank=True,
        null=True
    )
    purchase_date = models.DateField(
        verbose_name='Дата покупки',
        blank=True,
        null=True
    )
    installation_date = models.DateField(
        verbose_name='Дата установки',
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания записи'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    class Meta:
        verbose_name = 'АКБ'
        verbose_name_plural = 'АКБ'
        ordering = ['-created_at']

    def __str__(self):
        return f"АКБ {self.serial_number} ({self.capacity}Ач, {self.starting_current}А)"

    @property
    def parameters(self):
        """Возвращает строку с параметрами АКБ."""
        return f"{self.capacity}Ач, {self.starting_current}А, {self.voltage}В"

    @property
    def get_status_display_with_vehicle(self):
        """Возвращает статус с указанием техники, если привязан."""
        if self.status == 'on_vehicle' and self.vehicle:
            return f"На технике: {self.vehicle}"
        elif self.status == 'in_storage_linked' and self.vehicle:
            return f"На хранении (для: {self.vehicle})"
        return self.get_status_display()

    @property
    def current_slot(self):
        """Возвращает слот, в котором установлен АКБ."""
        if self.status == 'on_vehicle' and self.vehicle:
            return self.vehiclebatteryslot_set.filter(battery=self).first()
        return None

    def install_in_slot(self, vehicle, slot_number):
        """Установить АКБ в конкретный слот техники."""
        slot = VehicleBatterySlot.objects.get(vehicle=vehicle, slot_number=slot_number)
        slot.install_battery(self)

    def remove_from_slot(self):
        """Снять АКБ со слота."""
        slot = self.current_slot
        if slot:
            slot.remove_battery()


# Сигналы для безопасного удаления и изменения пользователей
@receiver(pre_delete, sender=CustomUser)
def handle_user_delete(sender, instance, **kwargs):
    """
    Обработчик для безопасного удаления пользователя.
    Обнуляет внешние ключи перед удалением.
    """
    # Импортируем здесь, чтобы избежать циклического импорта
    from .models import Vehicle, Work, RegistrationRequest

    # Обновляем связанные Vehicle объекты
    Vehicle.objects.filter(day_driver=instance).update(day_driver=None)
    Vehicle.objects.filter(night_driver=instance).update(night_driver=None)

    # Обновляем связанные Work объекты
    Work.objects.filter(created_by=instance).update(created_by=None)

    # Удаляем RegistrationRequest
    RegistrationRequest.objects.filter(user=instance).delete()


@receiver(pre_save, sender=CustomUser)
def handle_user_change(sender, instance, **kwargs):
    """
    Обработчик для безопасного изменения пользователя.
    Обрабатывает случаи, когда меняется роль пользователя или статус подтверждения.
    """
    if instance.pk:
        try:
            # Импортируем здесь, чтобы избежать циклического импорта
            from .models import Vehicle

            old_user = CustomUser.objects.get(pk=instance.pk)

            # Если пользователь больше не водитель (роль изменилась) или не подтвержден
            if (old_user.role == 'driver' and instance.role != 'driver') or \
                    (old_user.is_approved and not instance.is_approved and instance.role == 'driver'):
                # Удаляем пользователя из водителей в технике
                Vehicle.objects.filter(day_driver=instance).update(day_driver=None)
                Vehicle.objects.filter(night_driver=instance).update(night_driver=None)

        except CustomUser.DoesNotExist:
            pass  # Пользователь новый, нечего обрабатывать