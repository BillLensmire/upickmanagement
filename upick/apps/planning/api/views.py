from django.contrib.auth.mixins import LoginRequiredMixin
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from ..models import AnnualPlantPurchaseItem
from .serializers import AnnualPlantPurchaseItemSerializer
from apps.security.throttling import AuthenticatedUserRateThrottle, AnonymousUserRateThrottle

class AnnualPlantPurchaseItemViewSet(LoginRequiredMixin, viewsets.ReadOnlyModelViewSet):
    queryset = AnnualPlantPurchaseItem.objects.all()
    serializer_class = AnnualPlantPurchaseItemSerializer
    
    # Apply throttling to this viewset
    throttle_classes = [AuthenticatedUserRateThrottle, AnonymousUserRateThrottle]
