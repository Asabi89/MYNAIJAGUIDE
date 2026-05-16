// "My Reviews" interactions for expanding truncated review text.
(function () {
  document.querySelectorAll(".review-text-wrap").forEach(function (wrap) {
    var text = wrap.querySelector(".review-text");
    var button = wrap.querySelector(".review-toggle");
    if (!text || !button) {
      return;
    }

    if (text.scrollHeight > text.clientHeight + 2) {
      button.classList.remove("hidden");
    }
  });

  document.querySelectorAll(".review-toggle").forEach(function (button) {
    button.addEventListener("click", function () {
      var text = button.previousElementSibling;
      if (!text) {
        return;
      }

      var collapsed = text.classList.contains("line-clamp-3");
      text.classList.toggle("line-clamp-3", !collapsed);
      button.textContent = collapsed ? "See less" : "See more";
    });
  });
})();
