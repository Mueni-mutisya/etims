from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('pos/', views.pos, name='pos'),
    path('inventory/', views.inventory, name='inventory'),
    path('reports/', views.reports, name='reports'),
    path('api/sales/', views.SalesAPIView.as_view(), name='sales_api'),
    path('api/products/', views.ProductListCreateAPIView.as_view(), name='products_api'),
    path('api/products/<int:pk>/', views.ProductRetrieveUpdateDestroyAPIView.as_view(), name='product_detail_api'),
]