from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from django import forms
from .models import CustomUser, RegistrationRequest, Polygon, VehicleType, Driver, Vehicle, WorkCategory, Work, Battery, \
    VehicleBatterySlot


# Кастомная форма для безопасного редактирования пользователя
class CustomUserChangeForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = '__all__'

    def save(self, commit=True):
        # Дополнительная валидация перед сохранением
        return super().save(commit)


# Регистрация кастомной модели пользователя
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    form = CustomUserChangeForm
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_approved', 'is_staff', 'is_active')
    list_filter = ('role', 'is_approved', 'is_staff', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('username',)

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'email', 'phone_number')}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
        (_('Status_Tech Info'), {
            'fields': ('role', 'is_approved'),
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'role', 'is_approved'),
        }),
    )

    def delete_queryset(self, request, queryset):
        """Безопасное удаление пользователей через админку"""
        for user in queryset:
            # Обнуляем связанные объекты перед удалением
            Vehicle.objects.filter(day_driver=user).update(day_driver=None)
            Vehicle.objects.filter(night_driver=user).update(night_driver=None)
            Work.objects.filter(created_by=user).update(created_by=None)
        super().delete_queryset(request, queryset)

    def delete_model(self, request, obj):
        """Безопасное удаление одного пользователя"""
        Vehicle.objects.filter(day_driver=obj).update(day_driver=None)
        Vehicle.objects.filter(night_driver=obj).update(night_driver=None)
        Work.objects.filter(created_by=obj).update(created_by=None)
        super().delete_model(request, obj)


# Регистрация заявок на регистрацию
@admin.register(RegistrationRequest)
class RegistrationRequestAdmin(admin.ModelAdmin):
    list_display = ('user', 'requested_role', 'created_at', 'is_processed', 'processed_at')
    list_filter = ('is_processed', 'requested_role', 'created_at')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'processed_at')
    list_editable = ('is_processed',)
    actions = ['approve_selected_requests', 'reject_selected_requests']

    def approve_selected_requests(self, request, queryset):
        """Одобрить выбранные заявки"""
        for reg_request in queryset.filter(is_processed=False):
            user = reg_request.user
            user.is_approved = True
            user.role = reg_request.requested_role
            user.save()

            reg_request.is_processed = True
            reg_request.save()

        self.message_user(request, f"Одобрено {queryset.count()} заявок")

    approve_selected_requests.short_description = "Одобрить выбранные заявки"

    def reject_selected_requests(self, request, queryset):
        """Отклонить выбранные заявки"""
        for reg_request in queryset.filter(is_processed=False):
            reg_request.is_processed = True
            reg_request.save()

            user = reg_request.user
            user.is_active = False
            user.save()

        self.message_user(request, f"Отклонено {queryset.count()} заявок")

    reject_selected_requests.short_description = "Отклонить выбранные заявки"


@admin.register(Polygon)
class PolygonAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    list_editable = ('is_active',)


@admin.register(VehicleType)
class VehicleTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    search_fields = ('name', 'description')


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'middle_name', 'shift_type', 'is_active')
    list_filter = ('shift_type', 'is_active')
    search_fields = ('last_name', 'first_name', 'middle_name', 'phone_number')
    list_editable = ('is_active',)


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('name', 'polygon', 'vehicle_type', 'status', 'day_driver', 'night_driver', 'battery_slots')
    list_filter = ('polygon', 'vehicle_type', 'status')
    search_fields = ('name', 'license_plate', 'description')
    list_editable = ('status',)
    raw_id_fields = ('day_driver', 'night_driver')


@admin.register(WorkCategory)
class WorkCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    search_fields = ('name', 'description')


@admin.register(Work)
class WorkAdmin(admin.ModelAdmin):
    list_display = ('title', 'vehicle', 'work_category', 'status', 'created_at', 'created_by')
    list_filter = ('status', 'work_category', 'created_at')
    search_fields = ('title', 'description', 'vehicle__name')
    list_editable = ('status',)
    raw_id_fields = ('vehicle', 'created_by')
    date_hierarchy = 'created_at'


@admin.register(Battery)
class BatteryAdmin(admin.ModelAdmin):
    list_display = ('serial_number', 'capacity', 'starting_current', 'condition', 'status', 'vehicle',
                    'installation_date')
    list_filter = ('status', 'condition', 'purchase_date')
    search_fields = ('serial_number', 'notes', 'vehicle__name')
    list_editable = ('condition', 'status')
    raw_id_fields = ('vehicle',)
    date_hierarchy = 'purchase_date'


@admin.register(VehicleBatterySlot)
class VehicleBatterySlotAdmin(admin.ModelAdmin):
    list_display = ('vehicle', 'slot_number', 'battery', 'installed_at')
    list_filter = ('vehicle__polygon', 'slot_number')
    search_fields = ('vehicle__name', 'battery__serial_number')
    raw_id_fields = ('vehicle', 'battery')
    readonly_fields = ('installed_at',)


# Опционально: можно изменить заголовок админки
admin.site.site_header = "Status_Tech Administration"
admin.site.site_title = "Status_Tech Admin"
admin.site.index_title = "Управление системой Status_Tech"