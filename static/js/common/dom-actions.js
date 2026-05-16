// Shared DOM helpers used across templates .
(function () {
  function getTarget(trigger) {
    var targetSelector = trigger.getAttribute("data-dismiss-target");
    if (targetSelector) {
      return document.querySelector(targetSelector);
    }

    if (trigger.getAttribute("data-dismiss") === "closest") {
      var closestSelector = trigger.getAttribute("data-dismiss-closest") || "[role='alert'], .js-dismissible";
      return trigger.closest(closestSelector);
    }

    return null;
  }

  document.addEventListener("click", function (event) {
    var dismissTrigger = event.target.closest("[data-dismiss], [data-dismiss-target]");
    if (dismissTrigger) {
      var dismissTarget = getTarget(dismissTrigger);
      if (dismissTarget) {
        dismissTarget.remove();
      }
      return;
    }

    var inputTrigger = event.target.closest("[data-trigger-input]");
    if (inputTrigger) {
      var input = document.getElementById(inputTrigger.getAttribute("data-trigger-input"));
      if (input) {
        input.click();
      }
      return;
    }
  });

  document.addEventListener("change", function (event) {
    var submitTrigger = event.target.closest("[data-submit-on-change]");
    if (submitTrigger) {
      var formId = submitTrigger.getAttribute("data-submit-on-change");
      var form = formId && formId !== "self" ? document.getElementById(formId) : submitTrigger.form;
      if (form) {
        form.submit();
      }
    }

    var toggleTrigger = event.target.closest("[data-toggle-disabled-target]");
    if (toggleTrigger) {
      var target = document.getElementById(toggleTrigger.getAttribute("data-toggle-disabled-target"));
      if (target) {
        var invert = toggleTrigger.getAttribute("data-toggle-disabled-invert") === "true";
        target.disabled = invert ? toggleTrigger.checked : !toggleTrigger.checked;
      }
    }
  });

  document.addEventListener(
    "submit",
    function (event) {
      var form = event.target;
      var message = form.getAttribute("data-confirm-submit");
      if (message && !window.confirm(message)) {
        event.preventDefault();
      }
    },
    true
  );

  // Apply initial disabled state for controls driven by checkboxes or switches.
  document.querySelectorAll("[data-toggle-disabled-target]").forEach(function (toggle) {
    var target = document.getElementById(toggle.getAttribute("data-toggle-disabled-target"));
    if (!target) {
      return;
    }

    var invert = toggle.getAttribute("data-toggle-disabled-invert") === "true";
    target.disabled = invert ? toggle.checked : !toggle.checked;
  });
})();
