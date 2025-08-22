from django.urls import path
from . import views

app_name = 'motors'

urlpatterns = [
    # Home and motorcycles
    path('', views.motorcycle_list, name='motorcycle_list'),
    path('motorcycles/', views.motorcycle_list, name='motorcycle_list'),
    path('motorcycles/add/', views.motorcycle_create, name='motorcycle_create'),
    path('motorcycles/<int:pk>/edit/', views.motorcycle_update, name='motorcycle_update'),
    path('motorcycles/<int:pk>/delete/', views.motorcycle_delete, name='motorcycle_delete'),

    # Customers
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/add/', views.customer_create, name='customer_create'),
    path('customers/<int:pk>/', views.customer_detail, name='customer_detail'),
    path('customers/<int:pk>/edit/', views.customer_update, name='customer_update'),

    # Sales & invoices
    path('sales/add/', views.sale_create, name='sale_create'),
    path('invoices/<str:invoice_number>/', views.invoice_detail, name='invoice_detail'),

    # Maintenance
    path('maintenance/requests/', views.maintenance_list, name='maintenance_list'),
    path('maintenance/requests/add/', views.maintenance_create, name='maintenance_create'),
    path('maintenance/requests/<int:pk>/', views.maintenance_detail, name='maintenance_detail'),
    path('maintenance/requests/<int:pk>/assign/', views.maintenance_assign, name='maintenance_assign'),
    path('maintenance/requests/<int:pk>/status/', views.maintenance_update_status, name='maintenance_update_status'),
    path('maintenance/requests/<int:pk>/parts/add/', views.maintenance_add_part, name='maintenance_add_part'),

    # Inventory
    path('inventory/parts/', views.parts_list, name='parts_list'),
    path('inventory/parts/add/', views.part_create, name='part_create'),
    path('inventory/parts/<int:pk>/edit/', views.part_update, name='part_update'),

    # Reports
    path('reports/', views.reports_dashboard, name='reports_dashboard'),
]
