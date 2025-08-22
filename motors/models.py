from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Domain models
class Brand(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Motorcycle(models.Model):
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='motorcycles')
    name = models.CharField(max_length=100)
    year = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='motorcycles/', blank=True)

    def __str__(self):
        return f"{self.brand.name} {self.name} ({self.year})"


class Customer(models.Model):
    full_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name


class Technician(models.Model):
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='technician_profile')
    full_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=30, blank=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.full_name


class SparePart(models.Model):
    name = models.CharField(max_length=150)
    sku = models.CharField(max_length=50, unique=True)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    stock_quantity = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=5)

    def __str__(self):
        return f"{self.sku} - {self.name}"

    @property
    def is_low_stock(self) -> bool:
        return self.stock_quantity <= self.low_stock_threshold


class MaintenanceRequest(models.Model):
    class Status(models.TextChoices):
        NEW = 'NEW', 'New'
        SCHEDULED = 'SCHEDULED', 'Scheduled'
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        COMPLETED = 'COMPLETED', 'Completed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='maintenance_requests')
    motorcycle = models.ForeignKey(Motorcycle, on_delete=models.SET_NULL, null=True, blank=True, related_name='maintenance_requests')
    description = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    scheduled_at = models.DateTimeField(null=True, blank=True)
    assigned_technician = models.ForeignKey(Technician, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_requests')
    total_parts_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    labor_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"#{self.id} - {self.customer.full_name} ({self.get_status_display()})"

    @property
    def total_cost(self):
        return (self.total_parts_cost or 0) + (self.labor_cost or 0)


class MaintenancePartUsage(models.Model):
    maintenance_request = models.ForeignKey(MaintenanceRequest, on_delete=models.CASCADE, related_name='parts_usage')
    part = models.ForeignKey(SparePart, on_delete=models.PROTECT, related_name='usage_entries')
    quantity = models.PositiveIntegerField()
    line_total = models.DecimalField(max_digits=12, decimal_places=2, editable=False, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.line_total = self.part.unit_price * self.quantity
        super().save(*args, **kwargs)
        # Update aggregate parts cost and stock after saving
        agg = MaintenancePartUsage.objects.filter(maintenance_request=self.maintenance_request).aggregate(total=models.Sum('line_total'))
        self.maintenance_request.total_parts_cost = agg['total'] or 0
        self.maintenance_request.save(update_fields=['total_parts_cost', 'updated_at'])
        # Decrement inventory stock
        self.part.stock_quantity = models.F('stock_quantity') - self.quantity
        self.part.save(update_fields=['stock_quantity'])

    def __str__(self):
        return f"{self.part.name} x {self.quantity} for MR#{self.maintenance_request_id}"


class Sale(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='sales')
    motorcycle = models.ForeignKey(Motorcycle, on_delete=models.PROTECT, related_name='sales')
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2, editable=False, default=0)
    invoice_number = models.CharField(max_length=30, unique=True)
    created_at = models.DateTimeField(default=timezone.now)

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            # Simple auto invoice: INV-YYYYMMDD-HHMMSS-ID placeholder (ID only after first save)
            timestamp = timezone.now().strftime('%Y%m%d-%H%M%S')
            self.invoice_number = f"INV-{timestamp}"
        self.unit_price = self.unit_price or self.motorcycle.price
        self.total_price = (self.unit_price or 0) * (self.quantity or 0)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.customer.full_name}"
