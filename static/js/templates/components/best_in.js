// "Best in" swaps content to the visitor's most-viewed category when available.
(function () {
  var gradients = ["from-amber-50 to-orange-100", "from-green-50 to-emerald-100", "from-rose-50 to-pink-100"];
  var section = document.getElementById("best-in-section");
  if (!section) {
    return;
  }

  var serverSlug = section.getAttribute("data-category-slug") || "";

  function getTopCategory() {
    try {
      var history = JSON.parse(localStorage.getItem("mng_cat_hist") || "{}");
      var bestSlug = null;
      var bestCount = 0;

      Object.keys(history).forEach(function (slug) {
        if (history[slug] > bestCount) {
          bestSlug = slug;
          bestCount = history[slug];
        }
      });

      return bestSlug;
    } catch (error) {
      return null;
    }
  }

  function escapeHtml(value) {
    var element = document.createElement("div");
    element.textContent = value;
    return element.innerHTML;
  }

  function renderCards(businesses) {
    var grid = document.getElementById("best-in-grid");
    if (!grid) {
      return;
    }

    if (!businesses.length) {
      grid.innerHTML = '<div class="col-span-full py-12 text-center"><p class="text-muted text-sm">No top-rated businesses yet.</p></div>';
      return;
    }

    grid.innerHTML = "";
    businesses.forEach(function (business, index) {
      var gradient = gradients[index % gradients.length];
      var coverHtml = business.cover_image ? '<img src="' + business.cover_image + '" alt="" class="absolute inset-0 w-full h-full object-cover">' : "";
      var verifiedHtml = business.is_verified
        ? '<span class="inline-flex items-center gap-1 text-[11px] font-medium text-primary bg-primary-50 px-2 py-0.5 rounded-full"><svg class="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M9 12.75L11.25 15 15 9.75M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z"/></svg>Verified</span>'
        : "";

      var card = document.createElement("div");
      card.className = "group card overflow-hidden hover:shadow-md hover:border-primary/20 transition-all duration-300";
      card.innerHTML =
        '<div class="h-40 bg-gradient-to-br ' + gradient + ' relative overflow-hidden">' +
          coverHtml +
          '<div class="absolute top-3 right-3 bg-white/90 backdrop-blur-sm text-xs font-semibold text-ink px-2.5 py-1 rounded-full flex items-center gap-1">' +
            '<svg class="w-3 h-3 text-amber-400" fill="currentColor" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 0 0 .95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 0 0-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 0 0-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 0 0-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 0 0 .951-.69l1.07-3.292z"/></svg>' +
            business.avg_rating.toFixed(1) +
          "</div>" +
          '<div class="absolute bottom-3 left-4 flex items-center gap-1.5 bg-ink/60 backdrop-blur-sm text-white text-[10px] font-medium px-2.5 py-1 rounded-full">' +
            '<svg class="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M15 10.5a3 3 0 1 1-6 0 3 3 0 0 1 6 0z"/><path stroke-linecap="round" stroke-linejoin="round" d="M19.5 10.5c0 7.142-7.5 11.25-7.5 11.25S4.5 17.642 4.5 10.5a7.5 7.5 0 1 1 15 0z"/></svg>' +
            escapeHtml(business.city || "Lagos") +
          "</div>" +
        "</div>" +
        '<div class="p-5">' +
          '<a href="/business/' + business.slug + '/" class="font-heading font-semibold text-ink text-base mb-1 hover:text-primary transition-colors duration-200 block">' + escapeHtml(business.name) + "</a>" +
          '<p class="text-muted text-xs mb-3">' + escapeHtml(business.category) + "</p>" +
          '<div class="flex items-center justify-between">' +
            '<span class="text-xs text-muted">' + business.review_count + " review" + (business.review_count !== 1 ? "s" : "") + "</span>" +
            verifiedHtml +
          "</div>" +
        "</div>";
      grid.appendChild(card);
    });
  }

  var preferredSlug = getTopCategory();
  if (!preferredSlug || preferredSlug === serverSlug) {
    return;
  }

  fetch("/api/best-in/?category=" + encodeURIComponent(preferredSlug))
    .then(function (response) {
      return response.ok ? response.json() : null;
    })
    .then(function (data) {
      if (!data || !data.category) {
        return;
      }

      var title = document.getElementById("best-in-title");
      var subtitle = document.getElementById("best-in-subtitle");
      var seeAll = document.getElementById("best-in-see-all");
      var mobileLink = document.querySelector("#best-in-mobile-link a");

      title.textContent = "Best in " + data.category.name;
      subtitle.textContent = "The highest-rated " + data.category.name.toLowerCase() + " businesses.";
      seeAll.href = "/browse/?category=" + data.category.slug + "&sort=highest-rated";

      if (mobileLink) {
        mobileLink.href = "/browse/?category=" + data.category.slug + "&sort=highest-rated";
        mobileLink.innerHTML = 'See all ' + escapeHtml(data.category.name.toLowerCase()) + ' <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5"><path stroke-linecap="round" stroke-linejoin="round" d="M13 7l5 5m0 0l-5 5m5-5H6"/></svg>';
      }

      renderCards(data.businesses);
    });
})();
