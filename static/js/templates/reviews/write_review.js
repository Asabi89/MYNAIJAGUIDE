(function () {
  var page = document.getElementById("review-form-section");
  var searchInput = document.getElementById("business-search-input");
  var searchBtn = document.getElementById("search-btn");
  var suggestionsBox = document.getElementById("search-suggestions");
  var businessIdInput = document.getElementById("business_id_input");
  var reviewForm = document.getElementById("review-form");
  var noBusinessState = document.getElementById("no-business-state");
  var selectedBanner = document.getElementById("selected-business-banner");
  var selectedBizName = document.getElementById("selected-biz-name");
  var selectedBizMeta = document.getElementById("selected-biz-meta");
  var selectedBizLogo = document.getElementById("selected-biz-logo");
  var clearBtn = document.getElementById("clear-selected-biz");
  var recentSection = document.getElementById("recent-searches-section");
  var reviewBody = document.getElementById("review_body");
  var charCount = document.getElementById("charCount");
  var searchWrapper = document.getElementById("business-search-wrapper");

  if (!page || !searchInput || !reviewForm) {
    return;
  }

  var searchUrl = page.dataset.searchUrl || "/reviews/api/business-search/";
  var debounceTimer = null;
  var photoInput = document.getElementById("photo_upload");
  var previewBox = document.getElementById("photo_previews");
  var dropzone = document.getElementById("photo_dropzone");
  var collectedFiles = [];
  var RECENT_KEY = "mng_recent_biz";

  function escapeHtml(value) {
    var div = document.createElement("div");
    div.textContent = value || "";
    return div.innerHTML;
  }

  function getSelectedBusinessFromDataset() {
    if (!page.dataset.selectedBusinessId) {
      return null;
    }

    return {
      id: parseInt(page.dataset.selectedBusinessId, 10),
      name: page.dataset.selectedBusinessName || "",
      slug: page.dataset.selectedBusinessSlug || "",
      logo: page.dataset.selectedBusinessLogo || null,
      category: page.dataset.selectedBusinessCategory || "",
      city: page.dataset.selectedBusinessCity || "",
      state: page.dataset.selectedBusinessState || "",
      avg_rating: page.dataset.selectedBusinessAvgRating || "",
      review_count: parseInt(page.dataset.selectedBusinessReviewCount || "0", 10),
    };
  }

  if (reviewBody && charCount) {
    charCount.textContent = reviewBody.value.length;
    reviewBody.addEventListener("input", function () {
      charCount.textContent = reviewBody.value.length;
    });
  }

  // Keep recent searches lightweight and local to the browser so returning users
  // can jump back into common businesses without another search round-trip.
  function getRecent() {
    try {
      return JSON.parse(localStorage.getItem(RECENT_KEY)) || [];
    } catch (error) {
      return [];
    }
  }

  function saveRecent(business) {
    var recent = getRecent().filter(function (item) {
      return item.id !== business.id;
    });

    recent.unshift(business);
    if (recent.length > 3) {
      recent = recent.slice(0, 3);
    }

    localStorage.setItem(RECENT_KEY, JSON.stringify(recent));
    renderRecent();
  }

  function renderRecent() {
    var recent = getRecent();
    var container = recentSection ? recentSection.querySelector(".flex.gap-4") : null;

    if (!recentSection || !container) {
      return;
    }

    if (!recent.length) {
      recentSection.classList.add("hidden");
      container.innerHTML = "";
      return;
    }

    recentSection.classList.remove("hidden");
    container.innerHTML = "";

    recent.forEach(function (business) {
      var card = document.createElement("button");
      card.type = "button";
      card.className =
        "shrink-0 flex items-center gap-3 bg-white border border-slate-200 rounded-xl px-4 py-3 hover:border-primary/40 hover:shadow-sm transition-all duration-200 text-left min-w-[200px]";

      var logoHtml = business.logo
        ? '<img src="' + escapeHtml(business.logo) + '" alt="" class="w-9 h-9 rounded-lg object-cover">'
        : '<span class="font-heading font-bold text-primary text-sm">' + escapeHtml((business.name || "?").charAt(0)) + "</span>";

      card.innerHTML =
        '<div class="w-10 h-10 rounded-xl bg-slate-50 border border-slate-100 flex items-center justify-center overflow-hidden">' +
        logoHtml +
        "</div>" +
        '<div class="min-w-0">' +
        '<p class="text-sm font-semibold text-ink truncate">' +
        escapeHtml(business.name) +
        "</p>" +
        '<p class="text-xs text-muted truncate">' +
        escapeHtml(business.category || "") +
        (business.city ? " · " + escapeHtml(business.city) : "") +
        "</p>" +
        "</div>";

      card.addEventListener("click", function () {
        selectBusiness(business);
      });
      container.appendChild(card);
    });
  }

  function doSearch() {
    var query = searchInput.value.trim();
    if (query.length < 2) {
      suggestionsBox.classList.add("hidden");
      suggestionsBox.innerHTML = "";
      return;
    }

    fetch(searchUrl + "?q=" + encodeURIComponent(query))
      .then(function (response) {
        return response.json();
      })
      .then(function (data) {
        renderSuggestions(data.results || [], query);
      });
  }

  function renderSuggestions(results, query) {
    suggestionsBox.innerHTML = "";

    if (!results.length) {
      suggestionsBox.innerHTML =
        '<div class="px-4 py-6 text-center">' +
        '<p class="text-sm text-muted mb-1">No businesses found for "<strong class="text-ink">' +
        escapeHtml(query) +
        '</strong>"</p>' +
        '<p class="text-xs text-muted mb-3">Is this your business?</p>' +
        '<a href="/for-business/" class="inline-flex items-center gap-1.5 text-sm font-medium text-primary hover:underline">' +
        '<svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 4.5v15m7.5-7.5h-15"/></svg>' +
        "Claim &amp; add your business" +
        "</a>" +
        "</div>";
      suggestionsBox.classList.remove("hidden");
      return;
    }

    results.forEach(function (business) {
      var item = document.createElement("button");
      item.type = "button";
      item.className =
        "w-full flex items-center gap-3 px-4 py-2.5 hover:bg-slate-50 transition-colors duration-150 text-left border-b border-slate-100 last:border-b-0";

      var logoHtml = business.logo
        ? '<img src="' + escapeHtml(business.logo) + '" alt="" class="w-8 h-8 rounded-lg object-cover">'
        : '<span class="font-heading font-bold text-primary text-xs">' + escapeHtml((business.name || "?").charAt(0)) + "</span>";

      item.innerHTML =
        '<div class="w-8 h-8 rounded-lg bg-slate-50 border border-slate-100 flex items-center justify-center overflow-hidden shrink-0">' +
        logoHtml +
        "</div>" +
        '<div class="min-w-0 flex-1">' +
        '<p class="text-sm font-medium text-ink truncate">' +
        escapeHtml(business.name) +
        "</p>" +
        '<p class="text-xs text-muted truncate">' +
        escapeHtml(business.category || "") +
        (business.city ? " · " + escapeHtml(business.city) : "") +
        "</p>" +
        "</div>";

      item.addEventListener("click", function () {
        selectBusiness(business);
      });
      suggestionsBox.appendChild(item);
    });

    suggestionsBox.classList.remove("hidden");
  }

  function selectBusiness(business) {
    var logoHtml = business.logo
      ? '<img src="' + escapeHtml(business.logo) + '" alt="" class="w-9 h-9 rounded-lg object-cover">'
      : '<span class="font-heading font-bold text-primary text-sm">' + escapeHtml((business.name || "?").charAt(0)) + "</span>";

    businessIdInput.value = business.id;
    saveRecent(business);

    selectedBizLogo.innerHTML = logoHtml;
    selectedBizName.textContent = business.name;
    selectedBizMeta.textContent = (business.category || "") + (business.city ? " · " + business.city : "");

    selectedBanner.classList.remove("hidden");
    noBusinessState.classList.add("hidden");
    reviewForm.classList.remove("hidden");

    searchInput.value = "";
    suggestionsBox.classList.add("hidden");
    suggestionsBox.innerHTML = "";
  }

  function clearSelection() {
    businessIdInput.value = "";
    selectedBanner.classList.add("hidden");
    noBusinessState.classList.remove("hidden");
    reviewForm.classList.add("hidden");
    searchInput.focus();
  }

  searchInput.addEventListener("input", function () {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(doSearch, 300);
  });

  searchBtn.addEventListener("click", doSearch);

  searchInput.addEventListener("keydown", function (event) {
    if (event.key === "Enter") {
      event.preventDefault();
      doSearch();
    }
  });

  clearBtn.addEventListener("click", clearSelection);

  document.addEventListener("click", function (event) {
    if (!searchWrapper.contains(event.target)) {
      suggestionsBox.classList.add("hidden");
    }
  });

  var stars = document.querySelectorAll("#star-rating .star-btn");
  var ratingInput = document.getElementById("rating_value");
  var ratingLabel = document.getElementById("rating-label");
  var labels = ["", "Poor", "Fair", "Good", "Very Good", "Excellent"];
  var currentRating = parseInt(ratingInput.value || "0", 10);

  function highlightStars(count) {
    stars.forEach(function (star, index) {
      var svg = star.querySelector("svg");
      if (index < count) {
        svg.classList.remove("text-slate-300");
        svg.classList.add("text-yellow-400");
      } else {
        svg.classList.remove("text-yellow-400");
        svg.classList.add("text-slate-300");
      }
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

  var recommendButtons = document.querySelectorAll("#recommend-toggle .recommend-btn");
  var recommendInput = document.getElementById("recommend_value");

  recommendButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      var value = button.dataset.value;
      recommendInput.value = value;

      recommendButtons.forEach(function (item) {
        item.classList.remove("bg-primary", "text-white", "border-primary", "bg-slate-100", "text-ink", "border-slate-300");
        item.classList.add("bg-white", "text-muted", "border-slate-200");
      });

      if (value === "yes") {
        button.classList.remove("bg-white", "text-muted", "border-slate-200");
        button.classList.add("bg-primary", "text-white", "border-primary");
      } else {
        button.classList.remove("bg-white", "text-muted", "border-slate-200");
        button.classList.add("bg-slate-100", "text-ink", "border-slate-300");
      }
    });
  });

  function syncFilesToInput() {
    var dataTransfer = new DataTransfer();
    collectedFiles.forEach(function (file) {
      dataTransfer.items.add(file);
    });
    photoInput.files = dataTransfer.files;
  }

  function renderPreviews() {
    previewBox.innerHTML = "";

    if (!collectedFiles.length) {
      previewBox.classList.add("hidden");
      dropzone.querySelector(".text-sm").textContent = "Click to upload photos";
      syncFilesToInput();
      return;
    }

    previewBox.classList.remove("hidden");

    collectedFiles.forEach(function (file, index) {
      var wrapper = document.createElement("div");
      wrapper.className = "relative group";

      var reader = new FileReader();
      reader.onload = function (event) {
        wrapper.innerHTML =
          '<div class="w-20 h-20 rounded-lg overflow-hidden border border-slate-200">' +
          '<img src="' +
          event.target.result +
          '" alt="" class="w-full h-full object-cover">' +
          "</div>" +
          '<button type="button" data-idx="' +
          index +
          '" class="photo-remove-btn absolute -top-1.5 -right-1.5 w-5 h-5 rounded-full bg-red-500 text-white flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">' +
          '<svg class="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke-width="2.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M6 18 18 6M6 6l12 12"/></svg>' +
          "</button>";
      };
      reader.readAsDataURL(file);
      previewBox.appendChild(wrapper);
    });

    var count = collectedFiles.length;
    dropzone.querySelector(".text-sm").textContent = count + " photo" + (count > 1 ? "s" : "") + " selected";
    syncFilesToInput();
  }

  function addPhotoFiles(files) {
    var nextFiles = Array.isArray(files) ? files : Array.from(files);
    var reachedLimit = false;

    nextFiles.forEach(function (file) {
      if (file.type.indexOf("image/") !== 0) {
        return;
      }

      if (collectedFiles.length >= 5) {
        reachedLimit = true;
        return;
      }

      collectedFiles.push(file);
    });

    if (reachedLimit) {
      alert("You can upload up to 5 photos per review.");
    }

    renderPreviews();
  }

  photoInput.addEventListener("change", function () {
    addPhotoFiles(Array.from(photoInput.files));
  });

  dropzone.addEventListener("dragover", function (event) {
    event.preventDefault();
    dropzone.classList.add("border-primary/40", "bg-primary/[0.02]");
  });

  dropzone.addEventListener("dragleave", function () {
    dropzone.classList.remove("border-primary/40", "bg-primary/[0.02]");
  });

  dropzone.addEventListener("drop", function (event) {
    event.preventDefault();
    dropzone.classList.remove("border-primary/40", "bg-primary/[0.02]");
    addPhotoFiles(Array.from(event.dataTransfer.files || []));
  });

  previewBox.addEventListener("click", function (event) {
    var removeButton = event.target.closest(".photo-remove-btn");
    if (!removeButton) {
      return;
    }

    var index = parseInt(removeButton.dataset.idx, 10);
    collectedFiles.splice(index, 1);
    renderPreviews();
  });

  renderRecent();

  var selectedBusiness = getSelectedBusinessFromDataset();
  if (selectedBusiness) {
    selectBusiness(selectedBusiness);
  }
})();
