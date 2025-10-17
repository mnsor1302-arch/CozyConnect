$(document).ready(function() {
    var csrfToken = $('meta[name="csrf-token"]').attr('content');
    
    $.ajaxSetup({
        beforeSend: function(xhr, settings) {
            if (!/^(GET|HEAD|OPTIONS|TRACE)$/i.test(settings.type) && !this.crossDomain) {
                xhr.setRequestHeader("X-CSRFToken", csrfToken);
            }
        }
    });

    var originalSerialize = $.fn.serialize;
    $.fn.serialize = function() {
        var serialized = originalSerialize.call(this);
        if (serialized) {
            serialized += '&csrf_token=' + encodeURIComponent(csrfToken);
        } else {
            serialized = 'csrf_token=' + encodeURIComponent(csrfToken);
        }
        return serialized;
    };

    $('#sidebarToggle').on('click', function() {
        $('#sidebar-wrapper').toggleClass('d-none');
    });

    setTimeout(function() {
        $('.alert').fadeOut('slow');
    }, 5000);
});
