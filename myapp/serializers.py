import uuid
from rest_framework import serializers
from .models import Product, Sale, SaleItem

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'

class SaleItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = SaleItem
        fields = ['product', 'product_name', 'quantity', 'unit_price', 'total_price']

class SaleSerializer(serializers.ModelSerializer):
    items = SaleItemSerializer(many=True)
    invoice_number = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Sale
        fields = ['id', 'total_amount', 'tax_amount', 'invoice_number', 'etims_control_number', 'sync_status', 'created_at', 'items']
        read_only_fields = ['id', 'etims_control_number', 'sync_status', 'created_at']

    def create(self, validated_data):
        items_data = validated_data.pop('items', [])
        if not validated_data.get('invoice_number'):
            validated_data['invoice_number'] = f"INV-{uuid.uuid4().hex[:8].upper()}"
        
        # Create the sale first
        sale = Sale.objects.create(**validated_data)
        
        # Create associated sale items
        for item_data in items_data:
            SaleItem.objects.create(sale=sale, **item_data)
        
        return sale