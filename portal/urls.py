from django.urls import path
from . import views

urlpatterns = [
    # Основные страницы
    path('', views.index, name='index'),
    # path('dashboard/', views.dashboard, name='dashboard'),   отключение дашборд

    # Аутентификация
    path('register/', views.register, name='register'),
    path('login/', views.custom_login, name='login'),
    path('logout/', views.custom_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('pending-approval/', views.pending_approval, name='pending_approval'),

    # Админка
    path('approval-requests/', views.admin_approval_requests, name='admin_approval_requests'),
    path('approve-user/<int:user_id>/', views.approve_user, name='approve_user'),
    path('reject-user/<int:user_id>/', views.reject_user, name='reject_user'),

    # Полигоны и техника
    path('polygon/<int:polygon_id>/', views.polygon_detail, name='polygon_detail'),
    path('polygon/<int:polygon_id>/vehicle-type/<int:vehicle_type_id>/', views.vehicle_list, name='vehicle_list'),
    path('vehicle/<int:vehicle_id>/', views.vehicle_detail, name='vehicle_detail'),

    # Работы
    path('works/', views.work_list, name='work_list'),
    path('works/create/', views.work_create, name='work_create'),
    path('vehicle/<int:vehicle_id>/add-work/', views.add_work, name='add_work'),
    path('work/<int:work_id>/update-status/', views.update_work_status, name='update_work_status'),
    path('work/<int:work_id>/complete/', views.complete_work, name='complete_work'),

    # АКБ
    path('batteries/', views.battery_list, name='battery_list'),
    path('batteries/polygon/<int:polygon_id>/', views.battery_list, name='battery_list_by_polygon'),
    path('batteries/create/', views.battery_create, name='battery_create'),
    path('batteries/<int:pk>/', views.battery_detail, name='battery_detail'),
    path('batteries/<int:pk>/edit/', views.battery_edit, name='battery_edit'),
    path('batteries/add/', views.add_battery, name='add_battery'),
    path('batteries/<int:battery_id>/edit/', views.edit_battery, name='edit_battery'),
    path('vehicle/<int:vehicle_id>/install-battery/', views.install_battery, name='install_battery'),
    path('battery/<int:battery_id>/remove/', views.remove_battery, name='remove_battery'),

    # Быстрые операции с АКБ
    path('vehicle/<int:vehicle_id>/install-battery-quick/', views.install_battery_quick, name='install_battery_quick'),
    path('vehicle/<int:vehicle_id>/remove-battery-quick/', views.remove_battery_quick, name='remove_battery_quick'),
    path('vehicle/<int:vehicle_id>/slot/<int:slot_number>/install/', views.install_battery_to_slot,
         name='install_battery_to_slot'),
    path('vehicle/<int:vehicle_id>/slot/<int:slot_number>/remove/', views.remove_battery_from_slot,
         name='remove_battery_from_slot'),
]