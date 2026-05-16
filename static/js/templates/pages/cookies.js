// Cookie policy page action for reopening the consent flow.
(function () {
  var resetButton = document.getElementById("reset-cookie-preferences");
  if (!resetButton) {
    return;
  }

  resetButton.addEventListener("click", function () {
    localStorage.removeItem("mng_cookie_consent");
    localStorage.removeItem("mng_cookie_consent_date");
    window.location.reload();
  });
})();
