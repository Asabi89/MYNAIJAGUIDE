// Dashboard review list behavior for reply forms and truncating long reviews.
(function () {
  document.querySelectorAll(".reply-toggle-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      var reviewId = button.dataset.reviewId;
      if (!reviewId) {
        return;
      }

      var form = document.querySelector('.reply-form[data-review-id="' + reviewId + '"]');
      if (form) {
        form.classList.remove("hidden");
        button.classList.add("hidden");
        form.querySelector("textarea").focus();
      }
    });
  });

  document.querySelectorAll(".reply-cancel-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      var form = button.closest(".reply-form");
      if (!form) {
        return;
      }

      var reviewId = form.dataset.reviewId;
      form.classList.add("hidden");

      var toggleButton = document.querySelector('.reply-toggle-btn[data-review-id="' + reviewId + '"]');
      if (toggleButton) {
        toggleButton.classList.remove("hidden");
      }
    });
  });

  var maxLength = 300;
  document.querySelectorAll(".review-text").forEach(function (element) {
    var fullText = element.textContent;
    if (fullText.length <= maxLength) {
      return;
    }

    var truncated = fullText.slice(0, maxLength).replace(/\s+\S*$/, "") + "…";
    element.dataset.full = fullText;
    element.dataset.truncated = truncated;
    element.textContent = truncated;

    var button = document.createElement("button");
    button.type = "button";
    button.textContent = "See more";
    button.className = "text-dash text-sm font-medium hover:underline ml-1 cursor-pointer";
    button.addEventListener("click", function () {
      var expanded = element.dataset.expanded === "1";
      element.textContent = expanded ? element.dataset.truncated : element.dataset.full;
      button.textContent = expanded ? "See more" : "See less";
      element.dataset.expanded = expanded ? "0" : "1";
      element.appendChild(button);
    });

    element.appendChild(button);
  });
})();
