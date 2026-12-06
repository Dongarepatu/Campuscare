// Library seat booking functionality
$(document).ready(function() {
    // Seat selection
    $('.seat').click(function() {
        if ($(this).hasClass('seat-available')) {
            $('.seat').removeClass('seat-selected');
            $(this).addClass('seat-selected');
            $('#id_seat').val($(this).data('seat-id'));
        }
    });

    // Date change event
    $('#id_booking_date').change(function() {
        const date = $(this).val();
        if (date) {
            $.get('/library/api/seat-availability/', {date: date}, function(data) {
                updateSeatAvailability(data.seats);
            });
        }
    });

    function updateSeatAvailability(availableSeats) {
        $('.seat').each(function() {
            const seatId = $(this).data('seat-id');
            const isAvailable = availableSeats.some(seat => seat.id == seatId);
            
            if (isAvailable) {
                $(this).removeClass('seat-booked').addClass('seat-available');
            } else {
                $(this).removeClass('seat-available').addClass('seat-booked');
            }
        });
    }
});