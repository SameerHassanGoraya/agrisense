"""
Financial & Inventory Management Module Models
"""

from django.db import models
from django.utils import timezone

class Expense(models.Model):
    """Records of farm expenses"""
    EXPENSE_CATEGORY = [
        ('feed', 'Feed'),
        ('medication', 'Medication'),
        ('equipment', 'Equipment'),
        ('labor', 'Labor'),
        ('maintenance', 'Maintenance'),
        ('utilities', 'Utilities'),
        ('other', 'Other'),
    ]
    
    category = models.CharField(max_length=50, choices=EXPENSE_CATEGORY)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    vendor = models.CharField(max_length=100, blank=True)
    expense_date = models.DateField()
    invoice_number = models.CharField(max_length=100, blank=True)
    receipt_file = models.FileField(upload_to='expenses/', null=True, blank=True)
    created_by = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-expense_date']
    
    def __str__(self):
        return f"{self.category} - {self.amount} on {self.expense_date}"


class Revenue(models.Model):
    """Records of farm revenue"""
    REVENUE_SOURCE = [
        ('milk_sales', 'Milk Sales'),
        ('animal_sales', 'Animal Sales'),
        ('breeding_services', 'Breeding Services'),
        ('manure_sales', 'Manure Sales'),
        ('dairy_products', 'Dairy Products'),
        ('subsidies', 'Subsidies/Grants'),
        ('other', 'Other'),
    ]
    
    source = models.CharField(max_length=50, choices=REVENUE_SOURCE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True)
    quantity = models.FloatField(null=True, blank=True)  # for quantifiable revenue
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    buyer = models.CharField(max_length=100, blank=True)
    revenue_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-revenue_date']
    
    def __str__(self):
        return f"{self.source} - {self.amount} on {self.revenue_date}"


class Inventory(models.Model):
    """Inventory of supplies and materials"""
    ITEM_CATEGORY = [
        ('medication', 'Medication'),
        ('equipment', 'Equipment'),
        ('feed_supplement', 'Feed Supplement'),
        ('cleaning_supplies', 'Cleaning Supplies'),
        ('other', 'Other'),
    ]
    
    item_name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, choices=ITEM_CATEGORY)
    description = models.TextField(blank=True)
    quantity_in_stock = models.FloatField()
    unit = models.CharField(max_length=20)
    reorder_level = models.FloatField()
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)
    expiry_date = models.DateField(null=True, blank=True)
    location = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.item_name} - {self.quantity_in_stock} {self.unit}"


class InventoryTransaction(models.Model):
    """Tracks inventory transactions"""
    TRANSACTION_TYPE = [
        ('added', 'Added'),
        ('used', 'Used'),
        ('lost', 'Lost'),
        ('expired', 'Expired'),
    ]
    
    inventory_item = models.ForeignKey(Inventory, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE)
    quantity = models.FloatField()
    reason = models.CharField(max_length=200, blank=True)
    transaction_date = models.DateField()
    recorded_by = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-transaction_date']
    
    def __str__(self):
        return f"{self.transaction_type} - {self.inventory_item}"


class FinancialReport(models.Model):
    """Financial summary reports"""
    REPORT_PERIOD = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('yearly', 'Yearly'),
    ]
    
    period = models.CharField(max_length=20, choices=REPORT_PERIOD)
    period_start = models.DateField()
    period_end = models.DateField()
    total_revenue = models.DecimalField(max_digits=15, decimal_places=2)
    total_expenses = models.DecimalField(max_digits=15, decimal_places=2)
    net_income = models.DecimalField(max_digits=15, decimal_places=2)
    roi_percentage = models.FloatField()
    cost_per_liter_milk = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    generated_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-period_end']
    
    def __str__(self):
        return f"{self.period.capitalize()} Report - {self.period_end}"
