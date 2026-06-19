"""
Serializers for Financial & Inventory Management Module
"""

from rest_framework import serializers
from .models import (
    Expense,
    Revenue,
    Inventory,
    InventoryTransaction,
    FinancialReport,
)


class ExpenseSerializer(serializers.ModelSerializer):
    """Serializer for Expense model"""
    
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    
    class Meta:
        model = Expense
        fields = [
            'id',
            'category',
            'category_display',
            'amount',
            'description',
            'vendor',
            'expense_date',
            'invoice_number',
            'receipt_file',
            'created_by',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class RevenueSerializer(serializers.ModelSerializer):
    """Serializer for Revenue model"""
    
    source_display = serializers.CharField(source='get_source_display', read_only=True)
    
    class Meta:
        model = Revenue
        fields = [
            'id',
            'source',
            'source_display',
            'amount',
            'description',
            'quantity',
            'unit_price',
            'buyer',
            'revenue_date',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class InventoryTransactionSerializer(serializers.ModelSerializer):
    """Serializer for InventoryTransaction model"""
    
    transaction_type_display = serializers.CharField(source='get_transaction_type_display', read_only=True)
    item_name = serializers.CharField(source='inventory_item.item_name', read_only=True)
    
    class Meta:
        model = InventoryTransaction
        fields = [
            'id',
            'inventory_item',
            'item_name',
            'transaction_type',
            'transaction_type_display',
            'quantity',
            'reason',
            'transaction_date',
            'recorded_by',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class InventorySerializer(serializers.ModelSerializer):
    """Serializer for Inventory model"""
    
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    transactions = InventoryTransactionSerializer(read_only=True, many=True)
    needs_reorder = serializers.SerializerMethodField()
    
    def get_needs_reorder(self, obj):
        return obj.quantity_in_stock <= obj.reorder_level
    
    class Meta:
        model = Inventory
        fields = [
            'id',
            'item_name',
            'category',
            'category_display',
            'description',
            'quantity_in_stock',
            'unit',
            'reorder_level',
            'unit_cost',
            'expiry_date',
            'location',
            'needs_reorder',
            'transactions',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class FinancialReportSerializer(serializers.ModelSerializer):
    """Serializer for FinancialReport model"""
    
    period_display = serializers.CharField(source='get_period_display', read_only=True)
    profit_margin = serializers.SerializerMethodField()
    
    def get_profit_margin(self, obj):
        if obj.total_revenue == 0:
            return 0
        return (obj.net_income / obj.total_revenue) * 100 if obj.total_revenue > 0 else 0
    
    class Meta:
        model = FinancialReport
        fields = [
            'id',
            'period',
            'period_display',
            'period_start',
            'period_end',
            'total_revenue',
            'total_expenses',
            'net_income',
            'roi_percentage',
            'profit_margin',
            'cost_per_liter_milk',
            'generated_at',
            'created_at',
        ]
        read_only_fields = ['id', 'generated_at', 'created_at']
    
    class Meta:
        model = InventoryTransaction
        fields = ['id', 'inventory', 'inventory_name', 'transaction_type', 'quantity',
                  'unit_cost', 'total_cost', 'date', 'notes', 'created_by', 'created_at']
        read_only_fields = ['created_at']


class FinancialReportSerializer(serializers.ModelSerializer):
    """Serializer for FinancialReport model"""
    class Meta:
        model = FinancialReport
        fields = ['id', 'report_period', 'total_revenue', 'total_expenses', 'net_profit',
                  'profit_margin', 'roi', 'generated_by', 'file_path', 'created_at']
        read_only_fields = ['created_at']
