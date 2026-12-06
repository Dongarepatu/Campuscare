/**
 * CampusCare Library Booking System
 * Main JavaScript File
 */

// Global variables
let currentSeatSelection = null;
let refreshInterval = null;

// Initialize library functionality
document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    initTooltips();
    
    // Initialize popovers
    initPopovers();
    
    // Initialize seat selection
    initSeatSelection();
    
    // Initialize booking form validation
    initBookingForm();
    
    // Initialize real-time updates
    initRealTimeUpdates();
    
    // Initialize QR codes if on bookings page
    if (document.querySelector('.qr-code-container')) {
        initQRCodes();
    }
});

// Tooltip initialization
function initTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    const tooltipList = tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// Popover initialization
function initPopovers() {
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    const popoverList = popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

// Seat selection functionality
function initSeatSelection() {
    const seatElements = document.querySelectorAll('.seat-selectable');
    
    seatElements.forEach(seat => {
        seat.addEventListener('click', function() {
            if (this.classList.contains('available')) {
                // Deselect previous selection
                if (currentSeatSelection) {
                    currentSeatSelection.classList.remove('selected');
                }
                
                // Select new seat
                this.classList.add('selected');
                currentSeatSelection = this;
                
                // Update any booking forms
                updateBookingForm(this.dataset.seatId, this.dataset.seatNumber);
                
                // Show confirmation
                showToast('Seat selected: ' + this.dataset.seatNumber, 'success');
            }
        });
    });
}

// Update booking form with selected seat
function updateBookingForm(seatId, seatNumber) {
    const seatInput = document.getElementById('id_seat');
    if (seatInput) {
        seatInput.value = seatId;
        
        // Update display if exists
        const seatDisplay = document.getElementById('selected-seat-display');
        if (seatDisplay) {
            seatDisplay.textContent = seatNumber;
        }
    }
}

// Booking form validation
function initBookingForm() {
    const bookingForm = document.getElementById('booking-form');
    if (bookingForm) {
        bookingForm.addEventListener('submit', function(e) {
            const startTime = document.getElementById('id_start_time').value;
            const endTime = document.getElementById('id_end_time').value;
            
            if (!validateBookingTime(startTime, endTime)) {
                e.preventDefault();
                showToast('Invalid booking time selected', 'error');
            }
        });
    }
}

// Validate booking time
function validateBookingTime(startTime, endTime) {
    if (!startTime || !endTime) return false;
    
    const start = new Date('2000-01-01T' + startTime);
    const end = new Date('2000-01-01T' + endTime);
    const duration = (end - start) / (1000 * 60 * 60); // hours
    
    // Check if duration is valid (30 min to 4 hours)
    if (duration < 0.5 || duration > 4) {
        return false;
    }
    
    // Check if times are within library hours (8 AM - 10 PM)
    const startHour = start.getHours();
    const endHour = end.getHours();
    
    if (startHour < 8 || endHour > 22 || (endHour === 22 && end.getMinutes() > 0)) {
        return false;
    }
    
    return true;
}

// Real-time seat availability updates
function initRealTimeUpdates() {
    // Only run on pages that need updates
    if (document.querySelector('#seats-container') || document.querySelector('.seat-map-grid')) {
        refreshInterval = setInterval(updateSeatStatus, 30000); // Every 30 seconds
    }
}

// Update seat status via AJAX
function updateSeatStatus() {
    const dateInput = document.getElementById('date') || document.getElementById('id_date');
    const seatTypeSelect = document.getElementById('seat_type');
    
    if (dateInput) {
        const date = dateInput.value;
        const seatType = seatTypeSelect ? seatTypeSelect.value : '';
        
        fetch(`/library/api/seat-status/?date=${date}&seat_type=${seatType}`)
            .then(response => {
                if (!response.ok) throw new Error('Network response was not ok');
                return response.json();
            })
            .then(data => {
                updateSeatDisplay(data.seats);
            })
            .catch(error => {
                console.error('Error updating seat status:', error);
            });
    }
}

// Update seat display
function updateSeatDisplay(seats) {
    seats.forEach(seat => {
        const seatElement = document.querySelector(`[data-seat-id="${seat.id}"]`);
        if (seatElement) {
            const wasAvailable = seatElement.classList.contains('available');
            const isAvailable = seat.is_available && !seat.is_booked;
            
            if (wasAvailable !== isAvailable) {
                seatElement.classList.remove('available', 'booked', 'in-use');
                seatElement.classList.add(isAvailable ? 'available' : 
                    seat.is_booked ? 'booked' : 'in-use');
                
                // Add animation
                seatElement.classList.add('seat-status-change');
                setTimeout(() => {
                    seatElement.classList.remove('seat-status-change');
                }, 500);
            }
        }
    });
}

// QR Code initialization
function initQRCodes() {
    if (typeof QRCode !== 'undefined') {
        const qrContainers = document.querySelectorAll('.qr-code-generate');
        
        qrContainers.forEach(container => {
            const bookingId = container.dataset.bookingId;
            if (bookingId) {
                new QRCode(container, {
                    text: bookingId,
                    width: 100,
                    height: 100,
                    colorDark: '#000000',
                    colorLight: '#ffffff',
                    correctLevel: QRCode.CorrectLevel.H
                });
            }
        });
    }
}

// Toast notification system
function showToast(message, type = 'info') {
    // Remove existing toasts
    const existingToasts = document.querySelectorAll('.custom-toast');
    existingToasts.forEach(toast => toast.remove());
    
    // Create toast element
    const toast = document.createElement('div');
    toast.className = `custom-toast alert alert-${type} alert-dismissible fade show`;
    toast.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Style toast
    toast.style.position = 'fixed';
    toast.style.bottom = '20px';
    toast.style.right = '20px';
    toast.style.zIndex = '9999';
    toast.style.minWidth = '300px';
    toast.style.boxShadow = '0 5px 15px rgba(0,0,0,0.2)';
    
    // Add to page
    document.body.appendChild(toast);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (toast.parentNode) {
            toast.remove();
        }
    }, 5000);
}

// Date and time helpers
function formatDateForDisplay(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        weekday: 'long',
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

function formatTimeForDisplay(timeString) {
    if (!timeString) return '';
    const [hours, minutes] = timeString.split(':');
    const hour = parseInt(hours);
    const ampm = hour >= 12 ? 'PM' : 'AM';
    const hour12 = hour % 12 || 12;
    return `${hour12}:${minutes} ${ampm}`;
}

// Calculate duration between two times
function calculateDuration(startTime, endTime) {
    const [startHour, startMinute] = startTime.split(':').map(Number);
    const [endHour, endMinute] = endTime.split(':').map(Number);
    
    const startTotal = startHour * 60 + startMinute;
    const endTotal = endHour * 60 + endMinute;
    
    const durationMinutes = endTotal - startTotal;
    const hours = Math.floor(durationMinutes / 60);
    const minutes = durationMinutes % 60;
    
    if (hours === 0) {
        return `${minutes} minutes`;
    } else if (minutes === 0) {
        return `${hours} hour${hours > 1 ? 's' : ''}`;
    } else {
        return `${hours} hour${hours > 1 ? 's' : ''} ${minutes} minutes`;
    }
}

// Export functions for use in templates
window.libraryUtils = {
    formatDate: formatDateForDisplay,
    formatTime: formatTimeForDisplay,
    calculateDuration: calculateDuration,
    showToast: showToast,
    updateSeatStatus: updateSeatStatus
};

// Clean up on page unload
window.addEventListener('beforeunload', function() {
    if (refreshInterval) {
        clearInterval(refreshInterval);
    }
});