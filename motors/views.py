from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Sum, Count, Q, F
from django.contrib import messages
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
from .forms import (
    BrandForm,
    MotorcycleForm,
    CustomerForm,
    TechnicianForm,
    SparePartForm,
    MaintenanceRequestForm,
    MaintenanceAssignForm,
    MaintenanceStatusForm,
    MaintenancePartUsageForm,
    SaleForm,
)


# Motorcycles
def motorcycle_list(request):
    brand_filter = request.GET.get('brand')
    qs = Motorcycle.objects.all().select_related('brand')
    if brand_filter:
        qs = qs.filter(brand_id=brand_filter)
    context = {
        'motorcycles': qs,
        'brands': Brand.objects.all(),
        'selected_brand': brand_filter,
    }
    return render(request, 'motors/motorcycle_list.html', context)


@login_required
@permission_required('motors.add_motorcycle', raise_exception=True)
def motorcycle_create(request):
    if request.method == 'POST':
        form = MotorcycleForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Motorcycle created')
            return redirect('motors:motorcycle_list')
    else:
        form = MotorcycleForm()
    return render(request, 'motors/form.html', {'form': form, 'title': 'Add Motorcycle'})


@login_required
@permission_required('motors.change_motorcycle', raise_exception=True)
def motorcycle_update(request, pk):
    instance = get_object_or_404(Motorcycle, pk=pk)
    if request.method == 'POST':
        form = MotorcycleForm(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, 'Motorcycle updated')
            return redirect('motors:motorcycle_list')
    else:
        form = MotorcycleForm(instance=instance)
    return render(request, 'motors/form.html', {'form': form, 'title': 'Edit Motorcycle'})


@login_required
@permission_required('motors.delete_motorcycle', raise_exception=True)
def motorcycle_delete(request, pk):
    instance = get_object_or_404(Motorcycle, pk=pk)
    if request.method == 'POST':
        instance.delete()
        messages.success(request, 'Motorcycle deleted')
        return redirect('motors:motorcycle_list')
    return render(request, 'motors/confirm_delete.html', {'object': instance, 'title': 'Delete Motorcycle'})


# Customers
@permission_required('motors.view_customer', raise_exception=True)
def customer_list(request):
    customers = Customer.objects.all()
    return render(request, 'motors/customer_list.html', {'customers': customers})


@permission_required('motors.add_customer', raise_exception=True)
def customer_create(request):
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            customer = form.save()
            messages.success(request, 'Customer created')
            return redirect('motors:customer_detail', pk=customer.pk)
    else:
        form = CustomerForm()
    return render(request, 'motors/form.html', {'form': form, 'title': 'Add Customer'})


@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    sales = customer.sales.select_related('motorcycle').all()
    maintenance = customer.maintenance_requests.select_related('motorcycle', 'assigned_technician').all()
    return render(request, 'motors/customer_detail.html', {
        'customer': customer,
        'sales': sales,
        'maintenance_requests': maintenance,
    })


@permission_required('motors.change_customer', raise_exception=True)
def customer_update(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, 'Customer updated')
            return redirect('motors:customer_detail', pk=customer.pk)
    else:
        form = CustomerForm(instance=customer)
    return render(request, 'motors/form.html', {'form': form, 'title': 'Edit Customer'})


# Sales & invoice
@login_required
def sale_create(request):
    if request.method == 'POST':
        form = SaleForm(request.POST)
        if form.is_valid():
            sale = form.save()
            messages.success(request, 'Sale recorded')
            return redirect('motors:invoice_detail', invoice_number=sale.invoice_number)
    else:
        initial = {}
        motorcycle_id = request.GET.get('motorcycle') or request.GET.get('motorcycle_id')
        customer_id = request.GET.get('customer') or request.GET.get('customer_id')
        unit_price = request.GET.get('unit_price')
        if motorcycle_id:
            initial['motorcycle'] = motorcycle_id
        if customer_id:
            initial['customer'] = customer_id
        if unit_price:
            initial['unit_price'] = unit_price
        form = SaleForm(initial=initial)
    return render(request, 'motors/form.html', {'form': form, 'title': 'Record Sale'})


@login_required
def invoice_detail(request, invoice_number):
    sale = get_object_or_404(Sale, invoice_number=invoice_number)
    return render(request, 'motors/invoice.html', {'sale': sale})


# Maintenance workflow
@login_required
def maintenance_list(request):
    items = MaintenanceRequest.objects.select_related('customer', 'motorcycle', 'assigned_technician').all()
    status_filter = request.GET.get('status')
    if status_filter:
        items = items.filter(status=status_filter)
    return render(request, 'motors/maintenance_list.html', {'items': items})


@permission_required('motors.add_maintenancerequest', raise_exception=True)
def maintenance_create(request):
    if request.method == 'POST':
        form = MaintenanceRequestForm(request.POST)
        if form.is_valid():
            mr = form.save()
            messages.success(request, 'Maintenance request created')
            return redirect('motors:maintenance_detail', pk=mr.pk)
    else:
        form = MaintenanceRequestForm()
    return render(request, 'motors/form.html', {'form': form, 'title': 'Register Maintenance Request'})


@login_required
def maintenance_detail(request, pk):
    mr = get_object_or_404(MaintenanceRequest, pk=pk)
    parts_form = MaintenancePartUsageForm()
    return render(request, 'motors/maintenance_detail.html', {'mr': mr, 'parts_form': parts_form})


@permission_required('motors.change_maintenancerequest', raise_exception=True)
def maintenance_assign(request, pk):
    mr = get_object_or_404(MaintenanceRequest, pk=pk)
    if request.method == 'POST':
        form = MaintenanceAssignForm(request.POST, instance=mr)
        if form.is_valid():
            form.save()
            messages.success(request, 'Technician assigned and schedule set')
            return redirect('motors:maintenance_detail', pk=mr.pk)
    else:
        form = MaintenanceAssignForm(instance=mr)
    return render(request, 'motors/form.html', {'form': form, 'title': 'Assign Technician'})


@permission_required('motors.change_maintenancerequest', raise_exception=True)
def maintenance_update_status(request, pk):
    mr = get_object_or_404(MaintenanceRequest, pk=pk)
    if request.method == 'POST':
        form = MaintenanceStatusForm(request.POST, instance=mr)
        if form.is_valid():
            form.save()
            messages.success(request, 'Maintenance status updated')
            return redirect('motors:maintenance_detail', pk=mr.pk)
    else:
        form = MaintenanceStatusForm(instance=mr)
    return render(request, 'motors/form.html', {'form': form, 'title': 'Update Maintenance Status'})


@permission_required('motors.add_maintenancepartusage', raise_exception=True)
def maintenance_add_part(request, pk):
    mr = get_object_or_404(MaintenanceRequest, pk=pk)
    if request.method == 'POST':
        form = MaintenancePartUsageForm(request.POST)
        if form.is_valid():
            usage = form.save(commit=False)
            usage.maintenance_request = mr
            usage.save()
            messages.success(request, 'Part usage logged')
    return redirect('motors:maintenance_detail', pk=mr.pk)


# Inventory
@permission_required('motors.view_sparepart', raise_exception=True)
def parts_list(request):
    parts = SparePart.objects.all()
    return render(request, 'motors/parts_list.html', {'parts': parts})


@permission_required('motors.add_sparepart', raise_exception=True)
def part_create(request):
    if request.method == 'POST':
        form = SparePartForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Part added')
            return redirect('motors:parts_list')
    else:
        form = SparePartForm()
    return render(request, 'motors/form.html', {'form': form, 'title': 'Add Spare Part'})


@permission_required('motors.change_sparepart', raise_exception=True)
def part_update(request, pk):
    part = get_object_or_404(SparePart, pk=pk)
    if request.method == 'POST':
        form = SparePartForm(request.POST, instance=part)
        if form.is_valid():
            form.save()
            messages.success(request, 'Part updated')
            return redirect('motors:parts_list')
    else:
        form = SparePartForm(instance=part)
    return render(request, 'motors/form.html', {'form': form, 'title': 'Edit Spare Part'})


# Reports
@login_required
def reports_dashboard(request):
    sales_summary = Sale.objects.aggregate(total_revenue=Sum('total_price'), total_sales=Count('id'))
    maintenance_summary = MaintenanceRequest.objects.aggregate(total=Count('id'),
                                                               total_parts=Sum('total_parts_cost'),
                                                               total_labor=Sum('labor_cost'))
    maintenance_costs = (maintenance_summary.get('total_parts') or 0) + (maintenance_summary.get('total_labor') or 0)
    estimated_profit = (sales_summary.get('total_revenue') or 0) - maintenance_costs
    technician_perf = Technician.objects.annotate(completed=Count('assigned_requests', filter=Q(assigned_requests__status='COMPLETED')))
    low_stock = SparePart.objects.filter(stock_quantity__lte=F('low_stock_threshold')).count()
    context = {
        'sales_summary': sales_summary,
        'maintenance_summary': maintenance_summary,
        'technician_perf': technician_perf,
        'low_stock_count': low_stock,
        'estimated_profit': estimated_profit,
        'maintenance_costs': maintenance_costs,
    }
    return render(request, 'motors/reports_dashboard.html', context)
