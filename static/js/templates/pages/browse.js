// Browse page enhancements: live search suggestions and category visit tracking.
(function () {
  function escapeHtml(value) {
    var element = document.createElement("div");
    element.textContent = value;
    return element.innerHTML;
  }

  function initSearchSuggestions(inputId, boxId, wrapperId) {
    var input = document.getElementById(inputId);
    var box = document.getElementById(boxId);
    var wrapper = document.getElementById(wrapperId);
    if (!input || !box || !wrapper) {
      return;
    }

    var timer;

    function doSearch() {
      var query = input.value.trim();
      if (query.length < 2) {
        box.classList.add("hidden");
        box.innerHTML = "";
        return;
      }

      fetch("/reviews/api/business-search/?q=" + encodeURIComponent(query))
        .then(function (response) {
          return response.json();
        })
        .then(function (data) {
          box.innerHTML = "";
          if (!data.results.length) {
            box.classList.add("hidden");
            return;
          }

          data.results.forEach(function (business) {
            var item = document.createElement("a");
            var logoHtml = business.logo
              ? '<img src="' + business.logo + '" alt="" class="w-8 h-8 rounded-lg object-cover">'
              : '<span class="font-heading font-bold text-primary text-xs">' + escapeHtml(business.name.charAt(0)) + "</span>";

            item.href = "/business/" + business.slug + "/";
            item.className = "flex items-center gap-3 px-4 py-2.5 hover:bg-slate-50 transition-colors duration-150 border-b border-slate-100 last:border-b-0";
            item.innerHTML =
              '<div class="w-8 h-8 rounded-lg bg-slate-50 border border-slate-100 flex items-center justify-center overflow-hidden shrink-0">' + logoHtml + "</div>" +
              '<div class="min-w-0 flex-1">' +
              '<p class="text-sm font-medium text-ink truncate">' + escapeHtml(business.name) + "</p>" +
              '<p class="text-xs text-muted truncate">' + escapeHtml(business.category || "") + (business.city ? " · " + escapeHtml(business.city) : "") + "</p>" +
              "</div>";

            box.appendChild(item);
          });

          box.classList.remove("hidden");
        });
    }

    input.addEventListener("input", function () {
      window.clearTimeout(timer);
      timer = window.setTimeout(doSearch, 300);
    });

    input.addEventListener("focus", function () {
      if (input.value.trim().length >= 2 && box.children.length) {
        box.classList.remove("hidden");
      }
    });

    document.addEventListener("click", function (event) {
      if (!wrapper.contains(event.target)) {
        box.classList.add("hidden");
      }
    });
  }

  initSearchSuggestions("browse-search-input", "browse-suggestions", "browse-search-wrapper");

  var categoryTracker = document.getElementById("browse-search-wrapper");
  if (!categoryTracker) {
    return;
  }

  var activeCategory = categoryTracker.getAttribute("data-active-category");
  if (!activeCategory) {
    return;
  }

  try {
    var history = JSON.parse(localStorage.getItem("mng_cat_hist") || "{}");
    history[activeCategory] = (history[activeCategory] || 0) + 1;
    localStorage.setItem("mng_cat_hist", JSON.stringify(history));
  } catch (error) {
    // Ignore malformed local storage and continue without personalization history.
  }
})();
