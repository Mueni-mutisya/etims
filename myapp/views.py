from django.shortcuts import render
from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework import generics
from .models import Sale, Product
from .serializers import SaleSerializer, ProductSerializer
from .services import sync_to_etims
import uuid

def dashboard(request):
    return render(request, 'dashboard.html')

def pos(request):
    return render(request, 'pos.html')

def inventory(request):
    return render(request, 'inventory.html')

def reports(request):
    return render(request, 'reports.html')

class SalesAPIView(APIView):
    def get(self, request):
        sales = Sale.objects.all().order_by('-created_at')
        serializer = SaleSerializer(sales, many=True)
        return Response(serializer.data)

    def post(self, request):
        try:
            serializer = SaleSerializer(data=request.data)
            if serializer.is_valid():
                with transaction.atomic():
                    sale = serializer.save()

                    # Generate unique invoice number if not provided
                    if not sale.invoice_number:
                        sale.invoice_number = f"INV-{uuid.uuid4().hex[:8].upper()}"
                        sale.save()

                    # Sync to eTIMS
                    success, message = sync_to_etims(sale)

                    return Response({
                        'transaction_id': sale.id,
                        'invoice_number': sale.invoice_number,
                        'etims_status': 'SUCCESS' if success else 'FAILED',
                        'message': message
                    }, status=status.HTTP_201_CREATED)
            else:
                # Return detailed validation errors
                return Response({
                    'error': 'Validation failed',
                    'details': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({
                'error': str(e),
                'details': 'An unexpected error occurred during sale processing'
            }, status=status.HTTP_400_BAD_REQUEST)

class ProductListCreateAPIView(generics.ListCreateAPIView):
    queryset = Product.objects.all().order_by('name')
    serializer_class = ProductSerializer

class ProductRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
