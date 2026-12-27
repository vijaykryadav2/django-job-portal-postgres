document.addEventListener("DOMContentLoaded", function () {
    const roleSelect = document.getElementById("id_role");
    const companyWrapper = document.getElementById("field-wrapper-company_name");

    if (roleSelect && companyWrapper) {
        const toggleCompanyField = () => {
            const isEmployer = roleSelect.value === "employer";
            companyWrapper.style.display = isEmployer ? "block" : "none";
        };
        toggleCompanyField();
        roleSelect.addEventListener("change", toggleCompanyField);
    }
});
