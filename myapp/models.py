from django.db import models

class Shop(models.Model):
    kra_pin = models.CharField(max_length=20, unique=True)
    branch_id = models.CharField(max_length=20)
    etims_config_key = models.CharField(max_length=100)

    def __str__(self):
        return f"Shop {self.kra_pin}"

class Product(models.Model):
    TAX_TYPE_CHOICES = [
        ('VAT_16', 'VAT 16%'),
        ('EXEMPT', 'Exempt'),
        ('ZERO_RATED', 'Zero Rated'),
    ]

    name = models.CharField(max_length=200)
    sku = models.CharField(max_length=50, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    hs_code = models.CharField(max_length=20)
    tax_type = models.CharField(max_length=10, choices=TAX_TYPE_CHOICES, default='VAT_16')
    stock_level = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name

class Sale(models.Model):
    SYNC_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    ]

    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2)
    invoice_number = models.CharField(max_length=50, unique=True)
    etims_control_number = models.CharField(max_length=50, blank=True, null=True)
    sync_status = models.CharField(max_length=10, choices=SYNC_STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Sale {self.invoice_number}"

class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
