from django.contrib import admin
from .models import Shop, Product, Sale, SaleItem

@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):
    list_display = ['kra_pin', 'branch_id', 'etims_config_key']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'sku', 'price', 'tax_type', 'stock_level']
    search_fields = ['name', 'sku']

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'total_amount', 'tax_amount', 'sync_status', 'created_at']
    list_filter = ['sync_status', 'created_at']
    search_fields = ['invoice_number']

@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = ['sale', 'product', 'quantity', 'unit_price', 'total_price']
