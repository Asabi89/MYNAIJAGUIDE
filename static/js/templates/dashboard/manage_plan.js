// Manage plan page interactions for switching pricing between monthly and yearly views.
(function () {
  var toggle = document.getElementById("billing-toggle");
  var knob = document.getElementById("billing-knob");
  var labelMonthly = document.getElementById("label-monthly");
  var labelYearly = document.getElementById("label-yearly");

  if (!toggle || !knob || !labelMonthly || !labelYearly) {
    return;
  }

  var isYearly = false;

  function applyBillingState() {
    toggle.setAttribute("aria-checked", String(isYearly));
    knob.classList.toggle("translate-x-5", isYearly);
    knob.classList.toggle("translate-x-0", !isYearly);
    toggle.classList.toggle("bg-dash", isYearly);
    toggle.classList.toggle("bg-slate-200", !isYearly);
    labelMonthly.classList.toggle("text-ink", !isYearly);
    labelMonthly.classList.toggle("text-muted", isYearly);
    labelYearly.classList.toggle("text-ink", isYearly);
    labelYearly.classList.toggle("text-muted", !isYearly);

    document.querySelectorAll(".price-monthly").forEach(function (element) {
      element.classList.toggle("hidden", isYearly);
    });
    document.querySelectorAll(".price-yearly").forEach(function (element) {
      element.classList.toggle("hidden", !isYearly);
    });
    document.querySelectorAll(".billing-period").forEach(function (element) {
      element.textContent = isYearly ? "/year" : "/month";
    });
    document.querySelectorAll(".yearly-hint").forEach(function (element) {
      element.classList.toggle("hidden", isYearly);
    });
    document.querySelectorAll(".billing-input").forEach(function (element) {
      element.value = isYearly ? "yearly" : "monthly";
    });
  }

  toggle.addEventListener("click", function () {
    isYearly = !isYearly;
    applyBillingState();
  });

  applyBillingState();
})();
