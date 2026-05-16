// Shared review form behavior for star selection and character counting.
(function () {
  var reviewBody = document.getElementById("review_body");
  var counter = document.getElementById("charCount");
  if (reviewBody && counter) {
    counter.textContent = reviewBody.value.length;
    reviewBody.addEventListener("input", function () {
      counter.textContent = reviewBody.value.length;
    });
  }

  var stars = document.querySelectorAll("#star-rating .star-btn");
  var ratingInput = document.getElementById("rating_value");
  var ratingLabel = document.getElementById("rating-label");
  var labels = ["", "Poor", "Fair", "Good", "Very Good", "Excellent"];

  if (!stars.length || !ratingInput || !ratingLabel) {
    return;
  }

  var currentRating = parseInt(ratingInput.value, 10) || 0;

  function highlightStars(count) {
    stars.forEach(function (star, index) {
      var icon = star.querySelector("svg");
      if (!icon) {
        return;
      }

      icon.classList.toggle("text-yellow-400", index < count);
      icon.classList.toggle("text-slate-300", index >= count);
    });
  }

  stars.forEach(function (star) {
    star.addEventListener("mouseenter", function () {
      var value = parseInt(star.dataset.value, 10);
      highlightStars(value);
      ratingLabel.textContent = labels[value];
    });

    star.addEventListener("mouseleave", function () {
      highlightStars(currentRating);
      ratingLabel.textContent = currentRating ? labels[currentRating] : "Select a rating";
    });

    star.addEventListener("click", function () {
      currentRating = parseInt(star.dataset.value, 10);
      ratingInput.value = currentRating;
      highlightStars(currentRating);
      ratingLabel.textContent = labels[currentRating];
    });
  });

  if (currentRating > 0) {
    highlightStars(currentRating);
    ratingLabel.textContent = labels[currentRating];
  }
})();
