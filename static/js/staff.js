// Staff Module JavaScript
class StaffDashboard {
    constructor() {
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadRealTimeData();
    }

    bindEvents() {
        // Generate report button
        document.getElementById('generateReport')?.addEventListener('click', () => {
            this.generateReport();
        });

        // Delete item buttons
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('delete-item') || e.target.closest('.delete-item')) {
                const button = e.target.classList.contains('delete-item') ? e.target : e.target.closest('.delete-item');
                this.deleteItem(button);
            }
        });

        // Edit item buttons
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('edit-item') || e.target.closest('.edit-item')) {
                const button = e.target.classList.contains('edit-item') ? e.target : e.target.closest('.edit-item');
                this.editItem(button);
            }
        });

        // Toggle item availability
        document.addEventListener('change', (e) => {
            if (e.target.classList.contains('availability-toggle')) {
                this.toggleAvailability(e.target);
            }
        });
    }

    async generateReport() {
        const button = document.getElementById('generateReport') || document.querySelector('button[onclick="generateReport()"]');
        const originalText = button?.innerHTML;

        if (button) {
            button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating...';
            button.disabled = true;
        }

        try {
            const response = await fetch('/api/generate-report');
            
            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.style.display = 'none';
                a.href = url;
                
                // Get filename from response headers or use default
                const contentDisposition = response.headers.get('content-disposition');
                let filename = 'canteen_orders_report.xlsx';
                
                if (contentDisposition) {
                    const filenameMatch = contentDisposition.match(/filename="?(.+)"?/);
                    if (filenameMatch) {
                        filename = filenameMatch[1];
                    }
                }
                
                a.download = filename;
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                
                this.showToast('Report generated successfully!', 'success');
            } else {
                throw new Error('Failed to generate report');
            }
        } catch (error) {
            console.error('Error generating report:', error);
            this.showToast('Error generating report', 'error');
        } finally {
            if (button) {
                button.innerHTML = originalText;
                button.disabled = false;
            }
        }
    }

    async deleteItem(button) {
        const itemId = button.dataset.itemId;
        const itemName = button.dataset.itemName;

        if (!confirm(`Are you sure you want to delete "${itemName}"?`)) {
            return;
        }

        try {
            // In a real implementation, you would call your backend API
            // await fetch(`/api/items/${itemId}`, { method: 'DELETE' });
            
            // Simulate API call
            await new Promise(resolve => setTimeout(resolve, 1000));
            
            // Remove item from UI
            const itemElement = button.closest('.menu-item-card, tr');
            itemElement.classList.add('animate-shake');
            
            setTimeout(() => {
                itemElement.remove();
                this.showToast(`"${itemName}" deleted successfully`, 'success');
                this.updateStats();
            }, 500);
            
        } catch (error) {
            console.error('Error deleting item:', error);
            this.showToast('Error deleting item', 'error');
        }
    }

    editItem(button) {
        const itemId = button.dataset.itemId;
        // In a real implementation, you would open an edit modal or redirect to edit page
        this.showToast('Edit functionality would open here', 'info');
    }

    async toggleAvailability(checkbox) {
        const itemId = checkbox.dataset.itemId;
        const available = checkbox.checked;

        try {
            // In a real implementation, you would call your backend API
            // await fetch(`/api/items/${itemId}/availability`, {
            //     method: 'PATCH',
            //     headers: { 'Content-Type': 'application/json' },
            //     body: JSON.stringify({ available: available })
            // });
            
            // Simulate API call
            await new Promise(resolve => setTimeout(resolve, 500));
            
            const statusText = available ? 'available' : 'unavailable';
            this.showToast(`Item marked as ${statusText}`, 'success');
            
        } catch (error) {
            console.error('Error updating availability:', error);
            checkbox.checked = !available; // Revert on error
            this.showToast('Error updating availability', 'error');
        }
    }

    loadRealTimeData() {
        // In a real implementation, you would set up Firebase real-time listeners
        // For now, we'll simulate with periodic updates
        setInterval(() => {
            this.updateStats();
        }, 5000);

        this.updateStats();
    }

    updateStats() {
        // Simulate updating dashboard stats
        // In real implementation, these would come from Firebase
        const stats = {
            totalItems: Math.floor(Math.random() * 10) + 20,
            pendingOrders: Math.floor(Math.random() * 5) + 3,
            confirmedOrders: Math.floor(Math.random() * 20) + 30,
            totalRevenue: Math.floor(Math.random() * 5000) + 8000
        };

        document.getElementById('totalItems')?.textContent = stats.totalItems;
        document.getElementById('pendingOrders')?.textContent = stats.pendingOrders;
        document.getElementById('confirmedOrders')?.textContent = stats.confirmedOrders;
        document.getElementById('totalRevenue')?.textContent = `₹${stats.totalRevenue.toLocaleString()}`;
    }

    showToast(message, type = 'info') {
        // Create toast if it doesn't exist
        let toastContainer = document.querySelector('.toast-container');
        if (!toastContainer) {
            toastContainer = document.createElement('div');
            toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
            document.body.appendChild(toastContainer);
        }

        const toastId = 'toast-' + Date.now();
        const toastHTML = `
            <div id="${toastId}" class="toast align-items-center text-white border-0" role="alert">
                <div class="d-flex">
                    <div class="toast-body">
                        ${message}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        `;

        toastContainer.insertAdjacentHTML('beforeend', toastHTML);
        const toastElement = document.getElementById(toastId);

        // Set background color based on type
        if (type === 'success') {
            toastElement.classList.add('bg-success');
        } else if (type === 'error') {
            toastElement.classList.add('bg-danger');
        } else if (type === 'warning') {
            toastElement.classList.add('bg-warning');
        } else {
            toastElement.classList.add('bg-info');
        }

        const toast = new bootstrap.Toast(toastElement);
        toast.show();

        // Remove toast from DOM after it's hidden
        toastElement.addEventListener('hidden.bs.toast', () => {
            toastElement.remove();
        });
    }
}

// Initialize staff dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.staffDashboard = new StaffDashboard();
    
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    const tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
});

// Global function for generate report button
function generateReport() {
    if (window.staffDashboard) {
        window.staffDashboard.generateReport();
    }
}