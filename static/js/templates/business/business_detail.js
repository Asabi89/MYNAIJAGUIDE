(function () {
  var page = document.getElementById("business-detail-page");
  var lightbox = document.getElementById("lightbox");
  var lightboxImage = document.getElementById("lb-img");
  var lightboxPrev = document.getElementById("lb-prev");
  var lightboxNext = document.getElementById("lb-next");
  var mapEl = document.getElementById("business-map");
  var lightboxImages = [];
  var lightboxIndex = 0;

  if (!page) {
    return;
  }

  function getCsrfToken() {
    var match = document.cookie.match(/csrftoken=([^;]+)/);
    return match ? match[1] : "";
  }

  function updateReviewToggle(button) {
    var reviewText = button.previousElementSibling;
    if (!reviewText) {
      return;
    }

    if (reviewText.classList.contains("line-clamp-3")) {
      reviewText.classList.remove("line-clamp-3");
      button.textContent = "See less";
    } else {
      reviewText.classList.add("line-clamp-3");
      button.textContent = "See more";
    }
  }

  function toggleHelpful(button) {
    var reviewId = button.dataset.reviewId;
    if (!reviewId) {
      return;
    }

    fetch("/reviews/" + reviewId + "/helpful/", {
      method: "POST",
      headers: {
        "X-CSRFToken": getCsrfToken(),
        "X-Requested-With": "XMLHttpRequest",
      },
    })
      .then(function (response) {
        if (response.status === 302 || response.redirected) {
          window.location.href = "/accounts/login/?next=" + window.location.pathname;
          return null;
        }
        return response.json();
      })
      .then(function (data) {
        if (!data) {
          return;
        }

        var label = data.count > 0 ? "Helpful (" + data.count + ")" : "Helpful";
        button.querySelector("span").textContent = label;

        if (data.is_helpful) {
          button.classList.remove("text-muted");
          button.classList.add("text-primary");
        } else {
          button.classList.remove("text-primary");
          button.classList.add("text-muted");
        }
      });
  }

  function showLightboxImage() {
    if (!lightboxImages.length) {
      return;
    }

    lightboxImage.src = lightboxImages[lightboxIndex];
    lightboxPrev.style.display = lightboxImages.length > 1 ? "" : "none";
    lightboxNext.style.display = lightboxImages.length > 1 ? "" : "none";
  }

  function openLightbox(images, index) {
    lightboxImages = images;
    lightboxIndex = index;
    showLightboxImage();
    lightbox.classList.remove("hidden");
    lightbox.classList.add("flex");
    document.body.style.overflow = "hidden";
  }

  function closeLightbox() {
    lightbox.classList.add("hidden");
    lightbox.classList.remove("flex");
    document.body.style.overflow = "";
  }

  function navigateLightbox(direction) {
    if (!lightboxImages.length) {
      return;
    }
    lightboxIndex = (lightboxIndex + direction + lightboxImages.length) % lightboxImages.length;
    showLightboxImage();
  }

  document.querySelectorAll(".review-text-wrap").forEach(function (wrap) {
    var reviewText = wrap.querySelector(".review-text");
    var toggleButton = wrap.querySelector(".review-toggle");
    if (reviewText && toggleButton && reviewText.scrollHeight > reviewText.clientHeight + 2) {
      toggleButton.classList.remove("hidden");
    }
  });

  document.querySelectorAll(".review-toggle").forEach(function (button) {
    button.addEventListener("click", function () {
      updateReviewToggle(button);
    });
  });

  document.querySelectorAll(".helpful-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      toggleHelpful(button);
    });
  });

  document.querySelectorAll(".review-photo-trigger").forEach(function (button, index) {
    button.dataset.photoIndex = button.dataset.photoIndex || String(index);
    button.addEventListener("click", function () {
      var gallery = button.closest(".review-photo-gallery");
      if (!gallery) {
        return;
      }

      var images = Array.from(gallery.querySelectorAll(".lightbox-img")).map(function (image) {
        return image.dataset.src;
      });
      openLightbox(images, parseInt(button.dataset.photoIndex, 10));
    });
  });

  if (lightbox) {
    lightbox.addEventListener("click", function (event) {
      if (event.target === lightbox) {
        closeLightbox();
      }
    });
  }

  if (lightboxPrev) {
    lightboxPrev.addEventListener("click", function () {
      navigateLightbox(-1);
    });
  }

  if (lightboxNext) {
    lightboxNext.addEventListener("click", function () {
      navigateLightbox(1);
    });
  }

  document.querySelectorAll(".lightbox-close").forEach(function (button) {
    button.addEventListener("click", closeLightbox);
  });

  document.addEventListener("keydown", function (event) {
    if (!lightbox || lightbox.classList.contains("hidden")) {
      return;
    }

    if (event.key === "Escape") {
      closeLightbox();
    }
    if (event.key === "ArrowLeft") {
      navigateLightbox(-1);
    }
    if (event.key === "ArrowRight") {
      navigateLightbox(1);
    }
  });

  if (mapEl) {
    var lat = parseFloat(mapEl.dataset.latitude || "0");
    var lng = parseFloat(mapEl.dataset.longitude || "0");

    if (lat || lng) {
      var link = document.createElement("link");
      link.rel = "stylesheet";
      link.href = "https://unpkg.com/leaflet@1.9.4/dist/leaflet.css";
      document.head.appendChild(link);

      var script = document.createElement("script");
      script.src = "https://unpkg.com/leaflet@1.9.4/dist/leaflet.js";
      script.onload = function () {
        var map = L.map("business-map", { scrollWheelZoom: false }).setView([lat, lng], 15);

        L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
          attribution: "&copy; OpenStreetMap",
          maxZoom: 19,
        }).addTo(map);

        L.marker([lat, lng])
          .addTo(map)
          .bindPopup(
            "<strong>" +
              mapEl.dataset.businessName +
              "</strong><br>" +
              (mapEl.dataset.businessAddress || "")
          )
          .openPopup();
      };
      document.head.appendChild(script);
    }
  }

  // Track category visits locally so homepage components can tailor suggestions.
  if (page.dataset.categorySlug) {
    try {
      var history = JSON.parse(localStorage.getItem("mng_cat_hist") || "{}");
      var slug = page.dataset.categorySlug;
      history[slug] = (history[slug] || 0) + 1;
      localStorage.setItem("mng_cat_hist", JSON.stringify(history));
    } catch (error) {
      // Ignore storage failures without interrupting the page.
    }
  }
})();
