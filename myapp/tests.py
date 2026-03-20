from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Product, Sale


class InventoryAndPosAPITest(APITestCase):
    def setUp(self):
        self.product_data = {
            'sku': 'TESTSKU',
            'name': 'Test Product',
            'hs_code': '0101',
            'tax_type': 'VAT_16',
            'price': '123.45',
            'stock_level': 10
        }

    def test_product_create_update_delete(self):
        # Create
        response = self.client.post(reverse('products_api'), self.product_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        product_id = response.data['id']

        # Read
        self.assertTrue(Product.objects.filter(id=product_id).exists())
        product = Product.objects.get(id=product_id)
        self.assertEqual(product.name, 'Test Product')

        # Update
        update_data = self.product_data.copy()
        update_data['name'] = 'Updated Product'
        response = self.client.put(reverse('product_detail_api', args=[product_id]), update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        product.refresh_from_db()
        self.assertEqual(product.name, 'Updated Product')

        # Delete
        response = self.client.delete(reverse('product_detail_api', args=[product_id]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Product.objects.filter(id=product_id).exists())

    def test_sale_creation_and_report_endpoints(self):
        # Ensure at least one product exists
        product = Product.objects.create(**self.product_data)

        sale_payload = {
            'total_amount': '100.00',
            'tax_amount': '16.00',
            'items': [
                {
                    'product': product.id,
                    'quantity': 2,
                    'unit_price': '50.00',
                    'total_price': '100.00'
                }
            ]
        }

        response = self.client.post(reverse('sales_api'), sale_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('invoice_number', response.data)
        self.assertIn('etims_status', response.data)

        # sales listing
        response = self.client.get(reverse('sales_api'), format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(len(response.data) >= 1)

        # report data uses products and sales via endpoint available by path
        response_products = self.client.get(reverse('products_api'), format='json')
        self.assertEqual(response_products.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response_products.data), 1)

        # report requirements: totals computations
        total_products = len(response_products.data)
        total_sales = len(response.data)
        self.assertGreaterEqual(total_products, 1)
        self.assertGreaterEqual(total_sales, 1)

