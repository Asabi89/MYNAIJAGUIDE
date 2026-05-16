// Consumer account settings interactions for notification toggles and delete-account reveal.
(function () {
  document.querySelectorAll(".toggle-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      var isActive = button.dataset.active === "true";
      var knob = button.querySelector("span");

      button.dataset.active = isActive ? "false" : "true";
      button.setAttribute("aria-pressed", isActive ? "false" : "true");
      button.classList.toggle("bg-primary", !isActive);
      button.classList.toggle("bg-slate-300", isActive);

      if (knob) {
        knob.classList.toggle("translate-x-5", !isActive);
        knob.classList.toggle("translate-x-0", isActive);
      }
    });
  });

  var toggleButton = document.getElementById("delete-account-toggle");
  var confirmSection = document.getElementById("delete-account-confirm");
  var cancelButton = document.getElementById("delete-account-cancel");

  if (!toggleButton || !confirmSection || !cancelButton) {
    return;
  }

  toggleButton.addEventListener("click", function () {
    confirmSection.classList.remove("hidden");
    toggleButton.classList.add("hidden");
  });

  cancelButton.addEventListener("click", function () {
    confirmSection.classList.add("hidden");
    toggleButton.classList.remove("hidden");
  });
})();
