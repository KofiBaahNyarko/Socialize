// Socialize App JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Initialize Socket.IO if user is authenticated
    if (typeof io !== 'undefined') {
        initializeSocketIO();
    }

    // Initialize search functionality
    initializeSearch();

    // Initialize notifications
    initializeNotifications();

    // Initialize like/repost functionality
    initializeInteractions();

    // Initialize character counters
    initializeCharacterCounters();

    // Initialize image uploads
    initializeImageUploads();
});

// Socket.IO Functions
function initializeSocketIO() {
    const socket = io();
    
    socket.on('connect', function() {
        console.log('Connected to server');
    });

    socket.on('disconnect', function() {
        console.log('Disconnected from server');
    });

    socket.on('notify', function(data) {
        showNotification(data);
        updateNotificationBadge();
    });

    socket.on('dm:new', function(data) {
        showToast(`New message from ${data.sender.display_name}`, 'info');
        updateUnreadBadge();
    });

    // Store socket globally for use in other functions
    window.socket = socket;
}

// Search Functions
function initializeSearch() {
    const searchForm = document.getElementById('search-form');
    const searchInput = document.getElementById('search-input');
    
    if (searchForm && searchInput) {
        searchForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const query = searchInput.value.trim();
            if (query) {
                performSearch(query);
            }
        });

        // Real-time search as user types
        let searchTimeout;
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                const query = this.value.trim();
                if (query.length > 2) {
                    performSearch(query);
                }
            }, 300);
        });
    }
}

function performSearch(query) {
    fetch(`/api/search?q=${encodeURIComponent(query)}`)
        .then(response => response.json())
        .then(data => {
            displaySearchResults(data);
        })
        .catch(error => {
            console.error('Search error:', error);
        });
}

function displaySearchResults(data) {
    // This would display search results in a dropdown
    // Implementation depends on your UI requirements
    console.log('Search results:', data);
}

// Notification Functions
function initializeNotifications() {
    // Load notifications on page load
    loadNotifications();
    
    // Set up periodic notification updates
    setInterval(loadNotifications, 30000); // Every 30 seconds
}

function loadNotifications() {
    fetch('/api/notifications')
        .then(response => response.json())
        .then(data => {
            displayNotifications(data.notifications);
            updateNotificationBadge(data.notifications.filter(n => !n.read_at).length);
        })
        .catch(error => {
            console.error('Error loading notifications:', error);
        });
}

function displayNotifications(notifications) {
    const dropdown = document.getElementById('notifications-dropdown');
    if (!dropdown) return;

    dropdown.innerHTML = '<li><h6 class="dropdown-header">Notifications</h6></li>';

    if (notifications.length === 0) {
        dropdown.innerHTML += '<li><div class="dropdown-item text-center text-muted">No notifications</div></li>';
        return;
    }

    notifications.slice(0, 5).forEach(notification => {
        const item = document.createElement('li');
        item.className = 'notification-item';
        
        let content = '';
        switch (notification.kind) {
            case 'like':
                content = `${notification.payload.liker_handle} liked your post`;
                break;
            case 'repost':
                content = `${notification.payload.reposter_handle} reposted your post`;
                break;
            case 'follow':
                content = `${notification.payload.follower_handle} started following you`;
                break;
            case 'message':
                content = `New message from ${notification.payload.sender_handle}`;
                break;
            default:
                content = 'New notification';
        }

        item.innerHTML = `
            <div class="dropdown-item ${notification.read_at ? '' : 'fw-bold'}">
                <div class="d-flex justify-content-between">
                    <span>${content}</span>
                    <small class="text-muted">${formatTime(notification.created_at)}</small>
                </div>
            </div>
        `;

        item.addEventListener('click', function() {
            markNotificationRead(notification.id);
        });

        dropdown.appendChild(item);
    });

    dropdown.innerHTML += '<li><hr class="dropdown-divider"></li>';
    dropdown.innerHTML += '<li><a class="dropdown-item text-center" href="/notifications">View all notifications</a></li>';
}

function markNotificationRead(notificationId) {
    fetch(`/api/notifications/${notificationId}/read`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            loadNotifications(); // Reload notifications
        }
    })
    .catch(error => {
        console.error('Error marking notification as read:', error);
    });
}

function updateNotificationBadge(count = null) {
    const badge = document.getElementById('notification-badge');
    if (!badge) return;

    if (count === null) {
        // Load count from server
        fetch('/api/notifications')
            .then(response => response.json())
            .then(data => {
                const unreadCount = data.notifications.filter(n => !n.read_at).length;
                updateBadge(badge, unreadCount);
            });
    } else {
        updateBadge(badge, count);
    }
}

function updateUnreadBadge() {
    const badge = document.getElementById('unread-badge');
    if (badge) {
        // This would update the unread message count
        // Implementation depends on your message system
    }
}

function updateBadge(badge, count) {
    if (count > 0) {
        badge.textContent = count;
        badge.style.display = 'inline';
    } else {
        badge.style.display = 'none';
    }
}

// Interaction Functions (Like, Repost, Follow)
function initializeInteractions() {
    // Like buttons
    document.querySelectorAll('.like-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const postId = this.dataset.postId;
            toggleLike(postId, this);
        });
    });

    // Repost buttons
    document.querySelectorAll('.repost-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const postId = this.dataset.postId;
            toggleRepost(postId, this);
        });
    });

    // Follow buttons
    document.querySelectorAll('.follow-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const userId = this.dataset.userId;
            toggleFollow(userId, this);
        });
    });
}

function toggleLike(postId, button) {
    const icon = button.querySelector('i');
    const countSpan = button.querySelector('.like-count');
    
    // Optimistic update
    const isLiked = icon.classList.contains('bi-heart-fill');
    const currentCount = parseInt(countSpan.textContent);
    
    if (isLiked) {
        icon.className = 'bi bi-heart me-1';
        countSpan.textContent = currentCount - 1;
    } else {
        icon.className = 'bi bi-heart-fill text-danger me-1';
        countSpan.textContent = currentCount + 1;
    }

    fetch(`/api/like/${postId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update with server response
            if (data.action === 'liked') {
                icon.className = 'bi bi-heart-fill text-danger me-1';
            } else {
                icon.className = 'bi bi-heart me-1';
            }
            countSpan.textContent = data.like_count;
        } else {
            // Revert optimistic update
            if (isLiked) {
                icon.className = 'bi bi-heart-fill text-danger me-1';
                countSpan.textContent = currentCount;
            } else {
                icon.className = 'bi bi-heart me-1';
                countSpan.textContent = currentCount;
            }
            showToast('Error updating like', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        // Revert optimistic update
        if (isLiked) {
            icon.className = 'bi bi-heart-fill text-danger me-1';
            countSpan.textContent = currentCount;
        } else {
            icon.className = 'bi bi-heart me-1';
            countSpan.textContent = currentCount;
        }
        showToast('Error updating like', 'error');
    });
}

function toggleRepost(postId, button) {
    const icon = button.querySelector('i');
    const countSpan = button.querySelector('.repost-count');
    
    // Optimistic update
    const isReposted = icon.classList.contains('bi-arrow-repeat-fill');
    const currentCount = parseInt(countSpan.textContent);
    
    if (isReposted) {
        icon.className = 'bi bi-arrow-repeat me-1';
        countSpan.textContent = currentCount - 1;
    } else {
        icon.className = 'bi bi-arrow-repeat-fill text-success me-1';
        countSpan.textContent = currentCount + 1;
    }

    fetch(`/api/repost/${postId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update with server response
            if (data.action === 'reposted') {
                icon.className = 'bi bi-arrow-repeat-fill text-success me-1';
            } else {
                icon.className = 'bi bi-arrow-repeat me-1';
            }
            countSpan.textContent = data.repost_count;
        } else {
            // Revert optimistic update
            if (isReposted) {
                icon.className = 'bi bi-arrow-repeat-fill text-success me-1';
                countSpan.textContent = currentCount;
            } else {
                icon.className = 'bi bi-arrow-repeat me-1';
                countSpan.textContent = currentCount;
            }
            showToast('Error updating repost', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        // Revert optimistic update
        if (isReposted) {
            icon.className = 'bi bi-arrow-repeat-fill text-success me-1';
            countSpan.textContent = currentCount;
        } else {
            icon.className = 'bi bi-arrow-repeat me-1';
            countSpan.textContent = currentCount;
        }
        showToast('Error updating repost', 'error');
    });
}

function toggleFollow(userId, button) {
    const textSpan = button.querySelector('#follow-text');
    const isFollowing = textSpan.textContent === 'Following';
    
    // Optimistic update
    if (isFollowing) {
        textSpan.textContent = 'Follow';
        button.classList.remove('btn-outline-primary');
        button.classList.add('btn-primary');
    } else {
        textSpan.textContent = 'Following';
        button.classList.remove('btn-primary');
        button.classList.add('btn-outline-primary');
    }

    fetch(`/api/follow/${userId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update with server response
            if (data.action === 'followed') {
                textSpan.textContent = 'Following';
                button.classList.remove('btn-primary');
                button.classList.add('btn-outline-primary');
            } else {
                textSpan.textContent = 'Follow';
                button.classList.remove('btn-outline-primary');
                button.classList.add('btn-primary');
            }
        } else {
            // Revert optimistic update
            if (isFollowing) {
                textSpan.textContent = 'Following';
                button.classList.remove('btn-primary');
                button.classList.add('btn-outline-primary');
            } else {
                textSpan.textContent = 'Follow';
                button.classList.remove('btn-outline-primary');
                button.classList.add('btn-primary');
            }
            showToast(data.error || 'Error updating follow', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        // Revert optimistic update
        if (isFollowing) {
            textSpan.textContent = 'Following';
            button.classList.remove('btn-primary');
            button.classList.add('btn-outline-primary');
        } else {
            textSpan.textContent = 'Follow';
            button.classList.remove('btn-outline-primary');
            button.classList.add('btn-primary');
        }
        showToast('Error updating follow', 'error');
    });
}

// Character Counter Functions
function initializeCharacterCounters() {
    document.querySelectorAll('[maxlength]').forEach(input => {
        const maxLength = parseInt(input.getAttribute('maxlength'));
        if (maxLength) {
            setupCharacterCounter(input, maxLength);
        }
    });
}

function setupCharacterCounter(input, maxLength) {
    const counter = document.createElement('small');
    counter.className = 'char-counter';
    counter.textContent = `0/${maxLength}`;
    
    input.parentNode.appendChild(counter);
    
    input.addEventListener('input', function() {
        const count = this.value.length;
        counter.textContent = `${count}/${maxLength}`;
        
        // Update styling based on character count
        counter.className = 'char-counter';
        if (count > maxLength * 0.9) {
            counter.classList.add('warning');
        }
        if (count >= maxLength) {
            counter.classList.add('danger');
        }
    });
}

// Image Upload Functions
function initializeImageUploads() {
    document.querySelectorAll('input[type="file"][accept*="image"]').forEach(input => {
        input.addEventListener('change', function() {
            handleImageUpload(this);
        });
    });
}

function handleImageUpload(input) {
    const file = input.files[0];
    if (!file) return;

    // Validate file size (2MB max)
    if (file.size > 2 * 1024 * 1024) {
        showToast('Image too large. Maximum size is 2MB.', 'error');
        input.value = '';
        return;
    }

    // Validate file type
    const allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp'];
    if (!allowedTypes.includes(file.type)) {
        showToast('Invalid file type. Please upload an image.', 'error');
        input.value = '';
        return;
    }

    // Show preview
    const reader = new FileReader();
    reader.onload = function(e) {
        showImagePreview(e.target.result, input);
    };
    reader.readAsDataURL(file);
}

function showImagePreview(src, input) {
    // Remove existing preview
    const existingPreview = input.parentNode.querySelector('.image-preview');
    if (existingPreview) {
        existingPreview.remove();
    }

    // Create preview
    const preview = document.createElement('div');
    preview.className = 'image-preview mt-2';
    preview.innerHTML = `
        <img src="${src}" alt="Preview" class="img-fluid rounded" style="max-height: 200px;">
        <button type="button" class="remove-btn" onclick="removeImagePreview(this)">
            <i class="bi bi-x"></i>
        </button>
    `;

    input.parentNode.appendChild(preview);
}

function removeImagePreview(button) {
    const preview = button.closest('.image-preview');
    const input = preview.parentNode.querySelector('input[type="file"]');
    input.value = '';
    preview.remove();
}

// Utility Functions
function getCSRFToken() {
    const token = document.querySelector('meta[name=csrf-token]');
    return token ? token.content : '';
}

function showToast(message, type = 'info') {
    const toastContainer = getOrCreateToastContainer();
    
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type === 'success' ? 'success' : type === 'error' ? 'danger' : 'info'} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    toastContainer.appendChild(toast);
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    // Remove toast after it's hidden
    toast.addEventListener('hidden.bs.toast', () => {
        toast.remove();
    });
}

function getOrCreateToastContainer() {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container position-fixed top-0 end-0 p-3';
        container.style.zIndex = '1055';
        document.body.appendChild(container);
    }
    return container;
}

function showNotification(data) {
    // This would show a browser notification
    if ('Notification' in window && Notification.permission === 'granted') {
        new Notification('Socialize', {
            body: data.message,
            icon: '/static/favicon.ico'
        });
    }
}

function formatTime(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diff = now - date;
    
    if (diff < 60000) { // Less than 1 minute
        return 'Just now';
    } else if (diff < 3600000) { // Less than 1 hour
        const minutes = Math.floor(diff / 60000);
        return `${minutes}m ago`;
    } else if (diff < 86400000) { // Less than 1 day
        const hours = Math.floor(diff / 3600000);
        return `${hours}h ago`;
    } else {
        return date.toLocaleDateString();
    }
}

// Request notification permission
if ('Notification' in window && Notification.permission === 'default') {
    Notification.requestPermission();
}

// Export functions for global use
window.showToast = showToast;
window.removeImagePreview = removeImagePreview;
