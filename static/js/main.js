// Main JavaScript for common functionality
class CanteenApp {
    constructor() {
        this.init();
    }

    init() {
        this.bindEvents();
        this.initializeComponents();
        this.checkAuthentication();
    }

    bindEvents() {
        // Form submissions
        document.addEventListener('submit', (e) => {
            if (e.target.classList.contains('auth-form')) {
                e.preventDefault();
                this.handleAuthForm(e.target);
            }
        });

        // Password visibility toggle
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('toggle-password') || e.target.closest('.toggle-password')) {
                this.togglePasswordVisibility(e);
            }
        });

        // Back to top button
        window.addEventListener('scroll', this.handleScroll.bind(this));
        document.getElementById('backToTop')?.addEventListener('click', this.scrollToTop);
    }

    initializeComponents() {
        // Initialize AOS (Animate On Scroll) if needed
        this.initializeAnimations();
        
        // Initialize any other common components
        this.initializeCommonComponents();
    }

    initializeAnimations() {
        // Add intersection observer for scroll animations
        if ('IntersectionObserver' in window) {
            const observer = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add('animate-fade-in');
                    }
                });
            }, { threshold: 0.1 });

            document.querySelectorAll('.animate-on-scroll').forEach(el => {
                observer.observe(el);
            });
        }
    }

    initializeCommonComponents() {
        // Initialize any common components here
        console.log('Canteen App Initialized');
    }

    checkAuthentication() {
        // Check if user is authenticated and redirect if needed
        const protectedRoutes = ['/student/', '/staff/'];
        const currentPath = window.location.pathname;
        
        const isProtected = protectedRoutes.some(route => currentPath.startsWith(route));
        
        if (isProtected && !this.isAuthenticated()) {
            // Redirect to login based on route
            if (currentPath.startsWith('/student/')) {
                window.location.href = '/login/student';
            } else if (currentPath.startsWith('/staff/')) {
                window.location.href = '/login/staff';
            }
        }
    }

    isAuthenticated() {
        // Check if user is authenticated (simplified)
        // In real implementation, check session or token
        return document.body.classList.contains('authenticated');
    }

    async handleAuthForm(form) {
        const submitButton = form.querySelector('button[type="submit"]');
        const originalText = submitButton.innerHTML;
        
        // Show loading state
        submitButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
        submitButton.disabled = true;

        try {
            // Form will submit normally since we're not preventing default in a real scenario
            // This is just for demonstration
            await new Promise(resolve => setTimeout(resolve, 2000));
            
        } catch (error) {
            console.error('Auth error:', error);
            this.showToast('Authentication failed. Please try again.', 'error');
        } finally {
            submitButton.innerHTML = originalText;
            submitButton.disabled = false;
        }
    }

    togglePasswordVisibility(e) {
        const button = e.target.classList.contains('toggle-password') ? e.target : e.target.closest('.toggle-password');
        const passwordInput = button.previousElementSibling;
        
        if (passwordInput.type === 'password') {
            passwordInput.type = 'text';
            button.innerHTML = '<i class="fas fa-eye-slash"></i>';
        } else {
            passwordInput.type = 'password';
            button.innerHTML = '<i class="fas fa-eye"></i>';
        }
    }

    handleScroll() {
        const backToTop = document.getElementById('backToTop');
        if (!backToTop) return;

        if (window.pageYOffset > 300) {
            backToTop.style.display = 'block';
            backToTop.classList.add('animate-fade-in');
        } else {
            backToTop.style.display = 'none';
        }
    }

    scrollToTop() {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    }

    showToast(message, type = 'info') {
        // Implementation similar to student.js and staff.js
        console.log(`[${type.toUpperCase()}] ${message}`);
    }

    // Utility functions
    formatCurrency(amount) {
        return new Intl.NumberFormat('en-IN', {
            style: 'currency',
            currency: 'INR'
        }).format(amount);
    }

    formatDate(dateString) {
        return new Date(dateString).toLocaleDateString('en-IN', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    }

    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.canteenApp = new CanteenApp();
    
    // Add back to top button if it doesn't exist
    if (!document.getElementById('backToTop')) {
        const backToTop = document.createElement('button');
        backToTop.id = 'backToTop';
        backToTop.className = 'btn btn-primary btn-lg back-to-top';
        backToTop.innerHTML = '<i class="fas fa-chevron-up"></i>';
        backToTop.style.display = 'none';
        backToTop.style.position = 'fixed';
        backToTop.style.bottom = '20px';
        backToTop.style.right = '20px';
        backToTop.style.zIndex = '1000';
        backToTop.style.borderRadius = '50%';
        backToTop.style.width = '50px';
        backToTop.style.height = '50px';
        
        backToTop.addEventListener('click', () => {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
        
        document.body.appendChild(backToTop);
    }
});

// Global error handler
window.addEventListener('error', function(e) {
    console.error('Global error:', e.error);
});

// Online/Offline detection
window.addEventListener('online', function() {
    if (window.canteenApp) {
        window.canteenApp.showToast('Connection restored', 'success');
    }
});

window.addEventListener('offline', function() {
    if (window.canteenApp) {
        window.canteenApp.showToast('You are offline. Some features may not work.', 'warning');
    }
});