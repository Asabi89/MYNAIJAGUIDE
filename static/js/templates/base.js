// Base public layout behavior: fade transient messages after a short delay.
(function () {
  var container = document.getElementById("messages-container");
  if (!container) {
    return;
  }

  window.setTimeout(function () {
    container.style.transition = "opacity 0.5s";
    container.style.opacity = "0";
    window.setTimeout(function () {
      container.remove();
    }, 500);
  }, 5000);
})();
