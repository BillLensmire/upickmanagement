// Custom reminder timepicker helpers
(function() {
    function initTimepicker() {
        const timepickerInput = document.getElementById('timepicker');
        if (!timepickerInput) {
            return;
        }
        // Ensure tempus dominus is initialised if available
        if (typeof tempusDominus !== 'undefined') {
            new tempusDominus.TempusDominus(timepickerInput, {
                display: {
                    viewMode: 'clock',
                    components: {
                        calendar: false,
                        hours: true,
                        minutes: true,
                        seconds: false
                    }
                }
            });
        }
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initTimepicker);
    } else {
        initTimepicker();
    }
})();
