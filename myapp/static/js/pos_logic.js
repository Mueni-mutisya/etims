// pos_logic.js - Vanilla JS for POS functionality

document.addEventListener('DOMContentLoaded', function() {
    const cart = [];
    const cartItemsContainer = document.getElementById('cart-items');
    const subtotalElement = document.getElementById('subtotal');
    const vatElement = document.getElementById('vat');
    const totalElement = document.getElementById('total');
    const vatRate = 0.16; // 16% VAT

    // Function to format currency in KES
    function formatCurrency(amount) {
        return 'KES ' + amount.toLocaleString('en-KE', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    }

    function getCSRFToken() {
        // First try to get from window object (from template)
        if (window.csrfToken) {
            return window.csrfToken;
        }
        // Fallback: try to get from cookie
        const name = 'csrftoken=';
        const decoded = decodeURIComponent(document.cookie);
        const cookies = decoded.split(';');
        for (let i = 0; i < cookies.length; i++) {
            let c = cookies[i].trim();
            if (c.startsWith(name)) {
                return c.substring(name.length);
            }
        }
        // Last resort: get from input field
        const csrfInput = document.querySelector('[name=csrfmiddlewaretoken]');
        if (csrfInput) {
            return csrfInput.value;
        }
        return '';
    }

    // Function to update cart display and totals
    function updateCart() {
        cartItemsContainer.innerHTML = '';
        let subtotal = 0;

        cart.forEach((item, index) => {
            const itemTotal = item.price * item.quantity;
            subtotal += itemTotal;

            const itemElement = document.createElement('div');
            itemElement.className = 'd-flex justify-content-between align-items-center mb-2';
            itemElement.innerHTML = `
                <span>${item.name} (x${item.quantity})</span>
                <div>
                    <span>${formatCurrency(itemTotal)}</span>
                    <button class="btn btn-sm btn-outline-danger ms-2" onclick="removeFromCart(${index})">Remove</button>
                </div>
            `;
            cartItemsContainer.appendChild(itemElement);
        });

        const vat = subtotal * vatRate;
        const total = subtotal + vat;

        subtotalElement.textContent = formatCurrency(subtotal);
        vatElement.textContent = formatCurrency(vat);
        totalElement.textContent = formatCurrency(total);
    }

    // Function to add item to cart
    window.addToCart = function(productId, name, price) {
        const existingItem = cart.find(item => item.id === productId);
        if (existingItem) {
            existingItem.quantity += 1;
        } else {
            cart.push({ id: productId, name: name, price: parseFloat(price), quantity: 1 });
        }
        updateCart();
    };

    // Function to remove item from cart
    window.removeFromCart = function(index) {
        cart.splice(index, 1);
        updateCart();
    };

    // Function to complete sale and sync eTIMS
    window.completeSale = async function() {
        if (cart.length === 0) {
            alert('Cart is empty!');
            return;
        }

        const completeBtn = document.getElementById('completeSaleBtn');
        if (completeBtn) completeBtn.disabled = true;

        try {
            const subtotal = parseFloat(subtotalElement.textContent.replace('KES ', '').replace(/,/g, ''));
            const vat = parseFloat(vatElement.textContent.replace('KES ', '').replace(/,/g, ''));
            const total = parseFloat(totalElement.textContent.replace('KES ', '').replace(/,/g, ''));

            const invoiceData = {
                total_amount: total,
                tax_amount: vat,
                items: cart.map(item => ({
                    product: item.id,
                    quantity: item.quantity,
                    unit_price: item.price,
                    total_price: item.price * item.quantity
                }))
            };

            const csrfToken = getCSRFToken();
            console.log('CSRF Token:', csrfToken ? 'Present' : 'Missing');
            console.log('Invoice Data:', invoiceData);

            const response = await fetch('/api/sales/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken
                },
                body: JSON.stringify(invoiceData)
            });

            const data = await response.json();

            if (response.ok) {
                alert(`Sale completed! Invoice: ${data.invoice_number}, eTIMS Status: ${data.etims_status}`);
                cart.length = 0; // Clear cart
                updateCart();
            } else {
                const errorMessage = data.detail || data.error || JSON.stringify(data) || 'Unknown error';
                console.error('Server error:', data);
                alert('Error: ' + errorMessage);
            }
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred while processing the sale. Check console for details.');
        } finally {
            if (completeBtn) completeBtn.disabled = false;
        }
    };

    // Initial cart update
    updateCart();
});