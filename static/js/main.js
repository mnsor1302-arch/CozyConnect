$(document).ready(function() {
    $('#sidebarToggle').on('click', function() {
        $('#sidebar-wrapper').toggleClass('d-none');
    });

    setTimeout(function() {
        $('.alert').fadeOut('slow');
    }, 5000);
});
