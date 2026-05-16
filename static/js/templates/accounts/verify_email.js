// OTP entry flow for email verification, including paste handling and resend countdown.
(function () {
  var inputs = document.querySelectorAll(".otp-input");
  var hiddenInput = document.getElementById("otp-hidden");
  var form = document.getElementById("otp-form");
  var resendButton = document.getElementById("resend-btn");
  var resendTimer = document.getElementById("resend-timer");
  var resendForm = document.getElementById("resend-form");

  if (!inputs.length || !hiddenInput || !form || !resendButton || !resendTimer || !resendForm) {
    return;
  }

  function updateHidden() {
    var code = "";
    inputs.forEach(function (input) {
      code += input.value;
    });
    hiddenInput.value = code;
  }

  inputs.forEach(function (input, index) {
    input.addEventListener("input", function () {
      var value = input.value.replace(/\D/g, "");
      input.value = value.charAt(0) || "";
      updateHidden();

      if (value && index < inputs.length - 1) {
        inputs[index + 1].focus();
      }
    });

    input.addEventListener("keydown", function (event) {
      if (event.key === "Backspace" && !input.value && index > 0) {
        inputs[index - 1].focus();
        inputs[index - 1].value = "";
        updateHidden();
      }
    });

    input.addEventListener("paste", function (event) {
      event.preventDefault();
      var paste = (event.clipboardData || window.clipboardData).getData("text").replace(/\D/g, "").slice(0, 6);
      for (var i = 0; i < paste.length; i += 1) {
        if (inputs[i]) {
          inputs[i].value = paste[i];
        }
      }
      updateHidden();
      inputs[Math.min(paste.length, inputs.length - 1)].focus();
    });
  });

  form.addEventListener("submit", updateHidden);
  inputs[0].focus();

  function startCountdown(seconds) {
    resendButton.disabled = true;
    resendButton.classList.add("hidden");
    resendTimer.classList.remove("hidden");

    var remaining = seconds;
    resendTimer.textContent = "Resend in " + remaining + "s";

    var interval = window.setInterval(function () {
      remaining -= 1;
      resendTimer.textContent = "Resend in " + remaining + "s";

      if (remaining <= 0) {
        window.clearInterval(interval);
        resendButton.disabled = false;
        resendButton.classList.remove("hidden");
        resendTimer.classList.add("hidden");
      }
    }, 1000);
  }

  startCountdown(60);
  resendForm.addEventListener("submit", function () {
    startCountdown(60);
  });
})();
