// Shared account-form behavior for password visibility toggles and basic confirmation checks.
(function () {
  document.querySelectorAll(".password-toggle").forEach(function (button) {
    button.addEventListener("click", function () {
      var targetId = button.getAttribute("data-target");
      var input = document.getElementById(targetId);
      if (!input) {
        return;
      }

      var eyeOpen = button.querySelector(".eye-open");
      var eyeClosed = button.querySelector(".eye-closed");
      var reveal = input.type === "password";

      input.type = reveal ? "text" : "password";
      if (eyeOpen) {
        eyeOpen.classList.toggle("hidden", reveal);
      }
      if (eyeClosed) {
        eyeClosed.classList.toggle("hidden", !reveal);
      }
    });
  });

  var passwordOne = document.getElementById("id_password1");
  var passwordTwo = document.getElementById("id_password2");
  if (!passwordOne || !passwordTwo) {
    return;
  }

  var form = passwordOne.closest("form");
  if (!form) {
    return;
  }

  function removeMismatch() {
    var existing = passwordTwo.parentElement.parentElement.querySelector(".pw-mismatch");
    if (existing) {
      existing.remove();
    }
  }

  passwordTwo.addEventListener("input", removeMismatch);
  passwordOne.addEventListener("input", removeMismatch);

  form.addEventListener("submit", function (event) {
    removeMismatch();

    if (passwordOne.value && passwordTwo.value && passwordOne.value !== passwordTwo.value) {
      event.preventDefault();

      var message = document.createElement("p");
      message.className = "text-red-500 text-xs mt-1 pw-mismatch";
      message.textContent = "Passwords do not match.";
      passwordTwo.parentElement.parentElement.appendChild(message);
    }
  });
})();
