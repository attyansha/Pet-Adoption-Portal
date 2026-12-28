
document.addEventListener("DOMContentLoaded", function () {

    const logoInput = document.getElementById("id_profile-logo");
    const logoPreview = document.getElementById("logo-preview");
    const logoPlaceholder = document.getElementById("logo-placeholder");
    const removeButton = document.getElementById("remove-logo");
    const logoError = document.getElementById("logo-error");

    if (!logoInput || !logoPreview || !logoPlaceholder ||
        !removeButton || !logoError) {
        return;
    }

    const maximumSize = 2 * 1024 * 1024;

    const allowedTypes = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ];

    let previewUrl = null;


    function clearPreview() {

        if (previewUrl) {
            URL.revokeObjectURL(previewUrl);
            previewUrl = null;
        }

        logoPreview.removeAttribute("src");
        logoPreview.hidden = true;

        logoPlaceholder.hidden = false;
        removeButton.hidden = true;

    }


    function clearError() {

        logoError.textContent = "";
        logoError.hidden = true;

        logoInput.setCustomValidity("");

    }


    function showError(message) {

        logoError.textContent = message;
        logoError.hidden = false;

        logoInput.setCustomValidity(message);

    }


    logoInput.addEventListener("change", function () {

        clearPreview();
        clearError();

        const file = logoInput.files[0];

        if (!file) {
            return;
        }

        removeButton.hidden = false;


        // Validate image format

        if (!allowedTypes.includes(file.type)) {

            showError(
                "Only JPG, PNG and WEBP images are allowed."
            );

            return;

        }


        // Validate image size

        if (file.size > maximumSize) {

            showError(
                "Shelter logo must not exceed 2 MB."
            );

            return;

        }


        // Generate image preview

        previewUrl = URL.createObjectURL(file);

        logoPreview.src = previewUrl;

        logoPreview.hidden = false;
        logoPlaceholder.hidden = true;

    });


    logoPreview.addEventListener("error", function () {

        clearPreview();

        removeButton.hidden = false;

        showError(
            "The selected image could not be displayed."
        );

    });


    // Remove selected image

    removeButton.addEventListener("click", function () {

        logoInput.value = "";

        clearPreview();
        clearError();

    });

    const registrationForm = document.getElementById(
    "shelter-registration-form"
    );

    if (registrationForm) {

        registrationForm.addEventListener("submit", function (event) {

            if (!logoInput.validity.valid) {

                event.preventDefault();

                logoInput.scrollIntoView({
                    behavior: "smooth",
                    block: "center"
                });

                logoInput.focus();

                logoInput.reportValidity();

            }

        });

    }
});
