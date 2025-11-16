from django import forms
from django.db import models
from django.contrib.auth.forms import UserCreationForm
from .models import Work, WorkCategory, Battery, VehicleBatterySlot, CustomUser, RegistrationRequest, Vehicle


class CustomUserCreationForm(UserCreationForm):
    """Форма для регистрации нового пользователя"""
    role = forms.ChoiceField(
        choices=CustomUser.ROLE_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-select'
        }),
        label='Желаемая роль',
        help_text='Выберите роль для вашего аккаунта. Администратор подтвердит ваш выбор после проверки.'
    )

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите ваш email'
        }),
        label='Email'
    )

    phone_number = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите ваш телефон'
        }),
        label='Телефон'
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'phone_number', 'role', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите имя пользователя'
            }),
        }
        labels = {
            'username': 'Имя пользователя',
        }
        help_texts = {
            'username': 'Обязательное поле. Не более 150 символов. Только буквы, цифры и @/./+/-/_.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Настраиваем поля паролей
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})
        self.fields['password1'].label = 'Пароль'
        self.fields['password2'].label = 'Подтверждение пароля'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.phone_number = self.cleaned_data['phone_number']
        user.role = self.cleaned_data['role']
        user.is_approved = False  # Новые пользователи не подтверждены
        user.is_active = True

        if commit:
            user.save()
            # Создаем запрос на регистрацию (теперь это ForeignKey, можно создавать без проблем)
            RegistrationRequest.objects.create(
                user=user,
                requested_role=self.cleaned_data['role']
            )
        return user


class CustomAuthenticationForm(forms.Form):
    """Форма для аутентификации пользователя"""
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите имя пользователя'
        }),
        label='Имя пользователя'
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите пароль'
        }),
        label='Пароль'
    )


class UserProfileForm(forms.ModelForm):
    """Форма для редактирования профиля пользователя"""

    class Meta:
        model = CustomUser
        fields = ('first_name', 'last_name', 'email', 'phone_number')
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'first_name': 'Имя',
            'last_name': 'Фамилия',
            'email': 'Email',
            'phone_number': 'Телефон',
        }


class RegistrationRequestForm(forms.ModelForm):
    """Форма для обработки заявок на регистрацию (админка)"""

    class Meta:
        model = RegistrationRequest
        fields = ('requested_role', 'is_processed')
        widgets = {
            'requested_role': forms.Select(attrs={'class': 'form-select'}),
            'is_processed': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'requested_role': 'Запрошенная роль',
            'is_processed': 'Обработано',
        }


class WorkForm(forms.ModelForm):
    """Форма для создания новой работы"""

    class Meta:
        model = Work
        fields = ['title', 'work_category', 'description', 'vehicle']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите название работы'
            }),
            'work_category': forms.Select(attrs={
                'class': 'form-select'
            }),
            'vehicle': forms.Select(attrs={
                'class': 'form-select'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Опишите детали работы...'
            }),
        }
        labels = {
            'title': 'Название работы',
            'work_category': 'Категория',
            'vehicle': 'Техника',
            'description': 'Описание',
        }


class WorkStatusForm(forms.ModelForm):
    """Форма для изменения статуса работы"""

    class Meta:
        model = Work
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'})
        }
        labels = {
            'status': 'Статус работы'
        }


class BatteryForm(forms.ModelForm):
    """Форма для создания/редактирования АКБ"""

    class Meta:
        model = Battery
        fields = ['serial_number', 'capacity', 'starting_current', 'voltage',
                  'condition', 'status', 'vehicle', 'notes', 'purchase_date']
        widgets = {
            'serial_number': forms.TextInput(attrs={'class': 'form-control'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control'}),
            'starting_current': forms.NumberInput(attrs={'class': 'form-control'}),
            'voltage': forms.NumberInput(attrs={'class': 'form-control'}),
            'condition': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'vehicle': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'purchase_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
        labels = {
            'serial_number': 'Серийный номер',
            'capacity': 'Емкость (Ач)',
            'starting_current': 'Пусковой ток (А)',
            'voltage': 'Напряжение (В)',
            'condition': 'Состояние',
            'status': 'Статус размещения',
            'vehicle': 'Установлен на технике',
            'notes': 'Примечания',
            'purchase_date': 'Дата покупки',
        }


class BatteryInstallForm(forms.Form):
    """Форма для быстрой установки АКБ на технику"""
    battery = forms.ModelChoiceField(
        queryset=Battery.objects.filter(status='in_storage'),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Выберите АКБ'
    )


class BatterySlotInstallForm(forms.Form):
    """Форма для установки АКБ в конкретный слот"""
    battery = forms.ModelChoiceField(
        queryset=Battery.objects.filter(
            models.Q(status='in_storage') |
            models.Q(status='in_storage_linked')
        ),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Выберите АКБ'
    )
    slot_number = forms.ChoiceField(
        choices=VehicleBatterySlot.SLOT_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Выберите слот'
    )