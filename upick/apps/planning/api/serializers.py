from rest_framework import serializers
from ..models import AnnualPlantPurchaseItem

class AnnualPlantPurchaseItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnnualPlantPurchaseItem
        # Explicitly define fields to prevent exposing sensitive data
        fields = [
            'id', 'plant', 'quantity', 'unit_price', 'total_price',
            'purchase_date', 'supplier', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
