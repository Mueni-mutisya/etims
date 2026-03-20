import requests
from django.conf import settings
from .models import Sale

def sync_to_etims(sale):
    """
    Sync sale data to KRA eTIMS API.
    """
    # Transform sale data to eTIMS format
    etims_data = {
        "invoiceNumber": sale.invoice_number,
        "totalAmount": float(sale.total_amount),
        "taxAmount": float(sale.tax_amount),
        "items": [
            {
                "itemNm": item.product.name,
                "qty": item.quantity,
                "taxblAmt": float(item.total_price),
                "taxTyCd": item.product.tax_type,
                "hsCd": item.product.hs_code,
            }
            for item in sale.items.all()
        ]
    }

    # If eTIMS settings are not configured, mock success for local development
    kra_url = getattr(settings, 'KRA_API_URL', None)
    kra_key = getattr(settings, 'KRA_API_KEY', None)
    if not kra_url or not kra_key:
        sale.etims_control_number = 'LOCAL-MOCK'
        sale.sync_status = 'SUCCESS'
        sale.save()
        return True, 'Mock sync successful (eTIMS config missing)'

    headers = {
        'Authorization': f'Bearer {kra_key}',
        'Content-Type': 'application/json',
    }

    try:
        response = requests.post(kra_url, json=etims_data, headers=headers, timeout=30)
        if response.status_code == 200:
            data = response.json()
            sale.etims_control_number = data.get('controlNumber', '')
            sale.sync_status = 'SUCCESS'
            sale.save()
            return True, "Sync successful"
        else:
            sale.sync_status = 'FAILED'
            sale.save()
            return False, f"API error: {response.status_code} - {response.text}"
    except requests.RequestException as e:
        sale.sync_status = 'FAILED'
        sale.save()
        return False, f"Request failed: {str(e)}"