document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('privacy-settings-form');
    const resetForm = document.getElementById('reset-defaults-form');
    const banner = document.getElementById('unsaved-banner');
    const discardBtn = document.getElementById('js-discard-btn');
    const saveBannerBtn = document.getElementById('js-save-banner-btn');
    const resetBtn = document.getElementById('js-reset-btn');

    if (!form) return;

    // Capture the initial state of the form
    const initialValues = {};
    const inputs = form.querySelectorAll('input[type="checkbox"], select');

    function getInputValue(input) {
        if (input.type === 'checkbox') {
            return input.checked;
        }
        return input.value;
    }

    // Save initial state
    inputs.forEach(input => {
        initialValues[input.id] = getInputValue(input);
    });

    // Check if the current form state differs from the initial state
    function checkChanges() {
        let hasChanges = false;
        inputs.forEach(input => {
            const currentVal = getInputValue(input);
            const initialVal = initialValues[input.id];
            if (currentVal !== initialVal) {
                hasChanges = true;
            }
        });

        if (hasChanges) {
            banner.classList.add('show');
        } else {
            banner.classList.remove('show');
        }
    }

    // Attach listeners to all inputs
    inputs.forEach(input => {
        input.addEventListener('change', checkChanges);
        if (input.tagName === 'SELECT') {
            input.addEventListener('input', checkChanges);
        }
    });

    // Discard button resets the form to initial loaded values
    if (discardBtn) {
        discardBtn.addEventListener('click', () => {
            form.reset();
            // Re-evaluate check changes after form reset
            // Timeout to allow the reset event to finish processing
            setTimeout(checkChanges, 50);
        });
    }

    // Save changes button inside the floating banner submits the form
    if (saveBannerBtn) {
        saveBannerBtn.addEventListener('click', () => {
            form.submit();
        });
    }

    // Reset to defaults button displays confirmation prompt and triggers backend reset
    if (resetBtn && resetForm) {
        resetBtn.addEventListener('click', () => {
            const bypassConfirm = window.location.search.includes('bypass_confirm=true') || window.__bypassConfirm;
            const confirmed = bypassConfirm || confirm('Are you sure you want to restore all privacy settings to default values? This action will save immediately.');
            if (confirmed) {
                resetForm.submit();
            }
        });
    }
});
