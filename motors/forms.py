from django import forms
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


class BrandForm(forms.ModelForm):
    class Meta:
        model = Brand
        fields = ['name']


class MotorcycleForm(forms.ModelForm):
    class Meta:
        model = Motorcycle
        fields = ['brand', 'name', 'year', 'price', 'description', 'image']


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['full_name', 'phone_number', 'email', 'address']


class TechnicianForm(forms.ModelForm):
    class Meta:
        model = Technician
        fields = ['full_name', 'phone_number', 'active', 'user']


class SparePartForm(forms.ModelForm):
    class Meta:
        model = SparePart
        fields = ['name', 'sku', 'unit_price', 'stock_quantity', 'low_stock_threshold']


class MaintenanceRequestForm(forms.ModelForm):
    class Meta:
        model = MaintenanceRequest
        fields = ['customer', 'motorcycle', 'description']


class MaintenanceAssignForm(forms.ModelForm):
    class Meta:
        model = MaintenanceRequest
        fields = ['scheduled_at', 'assigned_technician']
        widgets = {
            'scheduled_at': forms.DateTimeInput(attrs={'type': 'datetime-local'})
        }


class MaintenanceStatusForm(forms.ModelForm):
    class Meta:
        model = MaintenanceRequest
        fields = ['status', 'labor_cost']


class MaintenancePartUsageForm(forms.ModelForm):
    class Meta:
        model = MaintenancePartUsage
        fields = ['part', 'quantity']


class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ['customer', 'motorcycle', 'quantity', 'unit_price', 'invoice_number']

