from django.contrib import admin
from .models import (
    Brand,
    Motorcycle,
    Customer,
    Technician,
    SparePart,
    MaintenanceRequest,
    MaintenancePartUsage,
    Sale,
)


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    search_fields = ['name']


@admin.register(Motorcycle)
class MotorcycleAdmin(admin.ModelAdmin):
    list_display = ['id', 'brand', 'name', 'year', 'price']
    list_filter = ['brand', 'year']
    search_fields = ['name', 'brand__name']


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['id', 'full_name', 'phone_number', 'email', 'created_at']
    search_fields = ['full_name', 'phone_number', 'email']


@admin.register(Technician)
class TechnicianAdmin(admin.ModelAdmin):
    list_display = ['id', 'full_name', 'phone_number', 'active']
    list_filter = ['active']
    search_fields = ['full_name', 'phone_number']


@admin.register(SparePart)
class SparePartAdmin(admin.ModelAdmin):
    list_display = ['id', 'sku', 'name', 'unit_price', 'stock_quantity', 'low_stock_threshold', 'is_low_stock']
    list_filter = ['stock_quantity']
    search_fields = ['sku', 'name']


class MaintenancePartUsageInline(admin.TabularInline):
    model = MaintenancePartUsage
    extra = 0


@admin.register(MaintenanceRequest)
class MaintenanceRequestAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'motorcycle', 'status', 'scheduled_at', 'assigned_technician', 'total_parts_cost', 'labor_cost', 'created_at']
    list_filter = ['status', 'assigned_technician']
    search_fields = ['customer__full_name', 'motorcycle__name', 'assigned_technician__full_name']
    inlines = [MaintenancePartUsageInline]


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['id', 'invoice_number', 'customer', 'motorcycle', 'quantity', 'unit_price', 'total_price', 'created_at']
    search_fields = ['invoice_number', 'customer__full_name', 'motorcycle__name']
