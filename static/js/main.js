$(document).ready(function() {
    var csrfToken = $('meta[name="csrf-token"]').attr('content');
    
    $.ajaxSetup({
        beforeSend: function(xhr, settings) {
            if (!/^(GET|HEAD|OPTIONS|TRACE)$/i.test(settings.type) && !this.crossDomain) {
                xhr.setRequestHeader("X-CSRFToken", csrfToken);
            }
        }
    });

    $('#sidebarToggle').on('click', function() {
        $('#sidebar-wrapper').toggleClass('d-none');
    });

    setTimeout(function() {
        $('.alert').fadeOut('slow');
    }, 5000);
});
