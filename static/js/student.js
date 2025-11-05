// Student Module JavaScript
class StudentCart {
    constructor() {
        this.cartItems = [];
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadCart();
    }

    bindEvents() {
        // Add to cart buttons
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('add-to-cart') || e.target.closest('.add-to-cart')) {
                const button = e.target.classList.contains('add-to-cart') ? e.target : e.target.closest('.add-to-cart');
                this.addToCart(button);
            }
        });

        // View details buttons
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('view-details') || e.target.closest('.view-details')) {
                const button = e.target.classList.contains('view-details') ? e.target : e.target.closest('.view-details');
                this.showItemDetails(button);
            }
        });

        // Quantity controls
        document.getElementById('increaseQuantity')?.addEventListener('click', () => {
            const input = document.getElementById('itemQuantity');
            input.value = parseInt(input.value) + 1;
        });

        document.getElementById('decreaseQuantity')?.addEventListener('click', () => {
            const input = document.getElementById('itemQuantity');
            if (parseInt(input.value) > 1) {
                input.value = parseInt(input.value) - 1;
            }
        });

        // Add to cart from modal
        document.getElementById('addToCartModal')?.addEventListener('click', () => {
            this.addToCartFromModal();
        });

        // Remove from cart
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('remove-from-cart') || e.target.closest('.remove-from-cart')) {
                const button = e.target.classList.contains('remove-from-cart') ? e.target : e.target.closest('.remove-from-cart');
                this.removeFromCart(button);
            }
        });

        // Update quantity in cart
        document.addEventListener('change', (e) => {
            if (e.target.classList.contains('cart-quantity')) {
                this.updateCartQuantity(e.target);
            }
        });

        // Place order
        document.getElementById('placeOrder')?.addEventListener('click', () => {
            this.placeOrder();
        });
    }

    async addToCart(button) {
        const itemId = button.dataset.itemId;
        const itemName = button.dataset.itemName;
        const quantity = 1;

        try {
            const response = await fetch('/api/cart/add', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    item_id: itemId,
                    quantity: quantity
                })
            });

            const result = await response.json();

            if (result.success) {
                this.showToast(`${itemName} added to cart!`, 'success');
                this.loadCart();
                
                // Add animation to button
                button.classList.add('animate-bounce');
                setTimeout(() => {
                    button.classList.remove('animate-bounce');
                }, 1000);
            } else {
                this.showToast('Failed to add item to cart', 'error');
            }
        } catch (error) {
            console.error('Error adding to cart:', error);
            this.showToast('Error adding item to cart', 'error');
        }
    }

    async addToCartFromModal() {
        const itemId = document.getElementById('addToCartModal').dataset.itemId;
        const quantity = parseInt(document.getElementById('itemQuantity').value);
        const itemName = document.getElementById('itemDetailsName').textContent;

        try {
            const response = await fetch('/api/cart/add', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    item_id: itemId,
                    quantity: quantity
                })
            });

            const result = await response.json();

            if (result.success) {
                this.showToast(`${quantity} x ${itemName} added to cart!`, 'success');
                this.loadCart();
                
                // Close modal
                const modal = bootstrap.Modal.getInstance(document.getElementById('itemDetailsModal'));
                modal.hide();
            } else {
                this.showToast('Failed to add item to cart', 'error');
            }
        } catch (error) {
            console.error('Error adding to cart:', error);
            this.showToast('Error adding item to cart', 'error');
        }
    }

    async loadCart() {
        try {
            const response = await fetch('/api/cart/get');
            const result = await response.json();

            if (result.success) {
                this.cartItems = result.cart;
                this.updateCartUI();
                this.updateCartCounter();
            }
        } catch (error) {
            console.error('Error loading cart:', error);
        }
    }

    updateCartUI() {
        const cartContainer = document.getElementById('cartItems');
        const cartTotal = document.getElementById('cartTotal');
        const emptyCart = document.getElementById('emptyCart');
        const cartContent = document.getElementById('cartContent');

        if (!cartContainer) return;

        if (this.cartItems.length === 0) {
            emptyCart?.classList.remove('d-none');
            cartContent?.classList.add('d-none');
            return;
        }

        emptyCart?.classList.add('d-none');
        cartContent?.classList.remove('d-none');

        let total = 0;
        cartContainer.innerHTML = '';

        this.cartItems.forEach((item, index) => {
            const itemTotal = item.item_details.price * item.quantity;
            total += itemTotal;

            const cartItemHTML = `
                <div class="cart-item animate-fade-in" style="animation-delay: ${index * 0.1}s">
                    <div class="row align-items-center">
                        <div class="col-md-2">
                            <img src="${item.item_details.image_url}" 
                                 alt="${item.item_details.name}" 
                                 class="img-fluid rounded"
                                 onerror="this.src='https://via.placeholder.com/100x100?text=Food'">
                        </div>
                        <div class="col-md-4">
                            <h6 class="mb-1">${item.item_details.name}</h6>
                            <p class="text-muted small mb-0">${item.item_details.category}</p>
                        </div>
                        <div class="col-md-2">
                            <span class="h6 text-success">₹${item.item_details.price.toFixed(2)}</span>
                        </div>
                        <div class="col-md-2">
                            <input type="number" 
                                   class="form-control cart-quantity" 
                                   value="${item.quantity}" 
                                   min="1"
                                   data-cart-id="${item.cart_id}">
                        </div>
                        <div class="col-md-2">
                            <div class="d-flex justify-content-between align-items-center">
                                <span class="h6 text-primary">₹${itemTotal.toFixed(2)}</span>
                                <button class="btn btn-outline-danger btn-sm remove-from-cart" 
                                        data-cart-id="${item.cart_id}">
                                    <i class="fas fa-trash"></i>
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            cartContainer.innerHTML += cartItemHTML;
        });

        if (cartTotal) {
            cartTotal.textContent = `₹${total.toFixed(2)}`;
        }
    }

    updateCartCounter() {
        const cartCounter = document.getElementById('cartCounter');
        const totalItems = this.cartItems.reduce((sum, item) => sum + item.quantity, 0);
        
        if (cartCounter) {
            cartCounter.textContent = totalItems;
            if (totalItems > 0) {
                cartCounter.classList.remove('d-none');
            } else {
                cartCounter.classList.add('d-none');
            }
        }
    }

    async removeFromCart(button) {
        const cartId = button.dataset.cartId;

        try {
            const response = await fetch(`/api/cart/remove/${cartId}`, {
                method: 'DELETE'
            });

            const result = await response.json();

            if (result.success) {
                this.showToast('Item removed from cart', 'success');
                this.loadCart();
            } else {
                this.showToast('Failed to remove item from cart', 'error');
            }
        } catch (error) {
            console.error('Error removing from cart:', error);
            this.showToast('Error removing item from cart', 'error');
        }
    }

    async updateCartQuantity(input) {
        const cartId = input.dataset.cartId;
        const quantity = parseInt(input.value);

        if (quantity < 1) {
            input.value = 1;
            return;
        }

        // In a real implementation, you would update the quantity in the backend
        // For now, we'll reload the cart and let the backend handle it
        this.loadCart();
    }

    async placeOrder() {
        if (this.cartItems.length === 0) {
            this.showToast('Your cart is empty', 'warning');
            return;
        }

        const button = document.getElementById('placeOrder');
        const originalText = button.innerHTML;
        
        button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Placing Order...';
        button.disabled = true;

        try {
            const response = await fetch('/api/order/place', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            const result = await response.json();

            if (result.success) {
                this.showToast(`Order placed successfully! Order ID: ${result.order_id}`, 'success');
                this.cartItems = [];
                this.updateCartUI();
                this.updateCartCounter();
                
                // Redirect to orders page after 2 seconds
                setTimeout(() => {
                    window.location.href = '/student/orders';
                }, 2000);
            } else {
                this.showToast(result.message || 'Failed to place order', 'error');
            }
        } catch (error) {
            console.error('Error placing order:', error);
            this.showToast('Error placing order', 'error');
        } finally {
            button.innerHTML = originalText;
            button.disabled = false;
        }
    }

    showItemDetails(button) {
        const item = JSON.parse(button.dataset.item);
        
        document.getElementById('itemDetailsTitle').textContent = item.name;
        document.getElementById('itemDetailsName').textContent = item.name;
        document.getElementById('itemDetailsDescription').textContent = item.description;
        document.getElementById('itemDetailsCategory').textContent = item.category.charAt(0).toUpperCase() + item.category.slice(1);
        document.getElementById('itemDetailsPrice').textContent = `₹${item.price.toFixed(2)}`;
        document.getElementById('itemDetailsImage').src = item.image_url;
        document.getElementById('itemQuantity').value = 1;
        document.getElementById('addToCartModal').dataset.itemId = Object.keys(menuItems).find(key => menuItems[key].name === item.name);

        const modal = new bootstrap.Modal(document.getElementById('itemDetailsModal'));
        modal.show();
    }

    showToast(message, type = 'info') {
        const toast = document.getElementById('successToast');
        const toastMessage = document.getElementById('toastMessage');
        
        // Update toast styles based on type
        toast.className = `toast align-items-center text-white border-0`;
        if (type === 'success') {
            toast.classList.add('bg-success');
        } else if (type === 'error') {
            toast.classList.add('bg-danger');
        } else if (type === 'warning') {
            toast.classList.add('bg-warning');
        } else {
            toast.classList.add('bg-info');
        }
        
        toastMessage.textContent = message;
        
        const bsToast = new bootstrap.Toast(toast);
        bsToast.show();
    }
}

// Initialize student cart when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.studentCart = new StudentCart();
    
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    const tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
});

// Global menu items variable (would be set by backend in real implementation)
const menuItems = {};