// Enhanced Authorization JavaScript for Yaqeen Islamic Search Engine
// Provides backward compatibility and modern session management

document.addEventListener("DOMContentLoaded", function () {
    // Global utility functions
    window.showAlert = function(message, type = 'info') {
        // Check if showAlert function exists in base template
        if (typeof showAlert === 'function') {
            showAlert(message, type);
        } else {
            // Fallback for older pages
            alert(message);
        }
    };

    // Session management utilities
    const SessionManager = {
        // Check if user is authenticated via backend
        async checkAuthentication() {
            try {
                const response = await fetch('/session-check');
                const data = await response.json();
                return data.authenticated ? data.user : null;
            } catch (error) {
                console.error('Authentication check failed:', error);
                return null;
            }
        },

        // Login user
        async login(email, password) {
            try {
                const response = await fetch('/login', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ email, password })
                });
                const data = await response.json();
                return { success: response.ok, data };
            } catch (error) {
                console.error('Login error:', error);
                return { success: false, data: { error: 'Connection error' } };
            }
        },

        // Register user
        async register(username, email, password) {
            try {
                const response = await fetch('/register', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ username, email, password })
                });
                const data = await response.json();
                return { success: response.ok, data };
            } catch (error) {
                console.error('Registration error:', error);
                return { success: false, data: { error: 'Connection error' } };
            }
        },

        // Logout user
        async logout() {
            try {
                const response = await fetch('/logout', { method: 'POST' });
                const data = await response.json();
                return { success: response.ok, data };
            } catch (error) {
                console.error('Logout error:', error);
                return { success: false, data: { error: 'Connection error' } };
            }
        }
    };

    // Make SessionManager globally available
    window.SessionManager = SessionManager;

    // Legacy form handlers for backward compatibility
    
    // User registration (legacy support)
    const registerForm = document.querySelector(".registercontainer form");
    if (registerForm) {
        registerForm.addEventListener("submit", async function (event) {
            event.preventDefault();
            const username = document.getElementById("username").value.trim();
            const email = document.getElementById("email").value.trim();
            const password = document.getElementById("password").value.trim();

            if (!username || !email || !password) {
                showAlert("يرجى ملء جميع الحقول!", 'warning');
                return;
            }
            if (password.length < 6) {
                showAlert("يجب أن تحتوي كلمة المرور على 6 أحرف على الأقل!", 'warning');
                return;
            }

            const result = await SessionManager.register(username, email, password);
            if (result.success) {
                showAlert(result.data.message || 'تم إنشاء الحساب بنجاح!', 'success');
                setTimeout(() => {
                    window.location.href = "/LoginPage.html";
                }, 1500);
            } else {
                showAlert(result.data.error || 'فشل في إنشاء الحساب', 'danger');
            }
        });
    }

    // User login (legacy support)
    const loginForm = document.querySelector(".Logincontainer form");
    if (loginForm) {
        loginForm.addEventListener("submit", async function (event) {
            event.preventDefault();
            const email = document.getElementById("email").value.trim();
            const password = document.getElementById("password").value.trim();

            if (!email || !password) {
                showAlert('يرجى إدخال البريد الإلكتروني وكلمة المرور', 'warning');
                return;
            }

            const result = await SessionManager.login(email, password);
            if (result.success) {
                showAlert(result.data.message || 'تم تسجيل الدخول بنجاح!', 'success');
                setTimeout(() => {
                    window.location.href = "/";
                }, 1500);
            } else {
                showAlert(result.data.error || 'فشل في تسجيل الدخول', 'danger');
            }
        });
    }

    // Legacy UI update function
    async function updateLoginStatus() {
        const user = await SessionManager.checkAuthentication();
        const loginLink = document.getElementById("login-link");
        const userInfo = document.getElementById("user-info");
        const username = document.getElementById("username");

        if (user && loginLink && userInfo && username) {
            username.textContent = user.username;
            loginLink.style.display = "none";
            userInfo.style.display = "block";
        }
    }

    // Call this function when the page loads
    updateLoginStatus();

    // Legacy logout handler
    const logoutButton = document.getElementById("logout-btn");
    if (logoutButton) {
        logoutButton.addEventListener("click", async function () {
            const result = await SessionManager.logout();
            if (result.success) {
                showAlert(result.data.message || 'تم تسجيل الخروج بنجاح!', 'success');
                setTimeout(() => {
                    window.location.href = "/";
                }, 1500);
            } else {
                showAlert('حدث خطأ أثناء تسجيل الخروج', 'danger');
            }
        });
    }

    // Enhanced search functionality for legacy pages
    window.enhancedSearch = function(query) {
        if (!query || query.trim() === '') {
            showAlert('يرجى إدخال نص للبحث', 'warning');
            return;
        }
        
        fetch(`/search?query=${encodeURIComponent(query.trim())}`)
            .then(response => response.json())
            .then(data => {
                // Handle search results
                if (typeof displaySearchResults === 'function') {
                    displaySearchResults(data, query);
                } else {
                    console.log('Search results:', data);
                }
            })
            .catch(error => {
                console.error('Search error:', error);
                showAlert('حدث خطأ أثناء البحث', 'danger');
            });
    };

    // Favorite management functions
    window.addToFavorites = async function(question, answer, source = '', url = '') {
        try {
            const response = await fetch('/api/favorites', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ question, answer, source, url })
            });
            const data = await response.json();
            
            if (response.ok) {
                showAlert('تم إضافة السؤال إلى المفضلة بنجاح', 'success');
            } else {
                showAlert(data.error || 'فشل في إضافة السؤال إلى المفضلة', 'danger');
            }
        } catch (error) {
            console.error('Add to favorites error:', error);
            showAlert('يجب تسجيل الدخول لحفظ المفضلة', 'warning');
        }
    };

    // Make utility functions globally available
    window.YaqeenUtils = {
        SessionManager,
        enhancedSearch: window.enhancedSearch,
        addToFavorites: window.addToFavorites,
        showAlert: window.showAlert
    };

    console.log('✅ Yaqeen Authorization System Loaded Successfully');
});
