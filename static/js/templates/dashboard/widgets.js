(function () {
  var app = document.getElementById("widgets-app");
  if (!app) {
    return;
  }

  var slug = app.dataset.slug || "";
  var host = app.dataset.host || "";
  var average = app.dataset.avg || "0";
  var total = app.dataset.total || "0";
  var preview = document.getElementById("preview-container");
  var embedCode = document.getElementById("embed-code");
  var copyButton = document.getElementById("copy-embed-btn");

  function parseReviews() {
    try {
      return JSON.parse(app.dataset.reviews || "[]");
    } catch (error) {
      return [];
    }
  }

  function escapeHtml(value) {
    var div = document.createElement("div");
    div.textContent = value || "";
    return div.innerHTML;
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }

    return new Promise(function (resolve, reject) {
      var temp = document.createElement("textarea");
      temp.value = text;
      temp.setAttribute("readonly", "");
      temp.style.position = "absolute";
      temp.style.left = "-9999px";
      document.body.appendChild(temp);
      temp.select();

      try {
        document.execCommand("copy");
        resolve();
      } catch (error) {
        reject(error);
      } finally {
        document.body.removeChild(temp);
      }
    });
  }

  var realReviews = parseReviews();
  var fallbackReviews = [
    { name: "Sarah M.", rating: 5, text: "Absolutely wonderful service! Will definitely recommend.", date: "2 days ago" },
    { name: "James C.", rating: 4, text: "Great experience overall. Professional team.", date: "5 days ago" },
    { name: "Maria S.", rating: 5, text: "Exceeded my expectations in every way.", date: "1 week ago" },
    { name: "David O.", rating: 5, text: "Best service I've found! Highly recommended.", date: "2 weeks ago" },
    { name: "Emma T.", rating: 4, text: "Very good. Room for minor improvements.", date: "3 weeks ago" },
  ];
  var reviewData = realReviews.length ? realReviews : fallbackReviews;

  var state = {
    type: "badge",
    theme: "light",
    accent: "#3454D1",
    maxReviews: 5,
    showStars: true,
    showDates: true,
    showBadge: true,
    radius: 16,
  };

  function activateGroup(selector, activeEl) {
    document.querySelectorAll(selector).forEach(function (button) {
      button.classList.remove("active", "border-dash", "bg-dash/5", "text-dash");
      button.classList.add("border-slate-200", "text-slate-500");
    });

    activeEl.classList.add("active", "border-dash", "bg-dash/5", "text-dash");
    activeEl.classList.remove("border-slate-200", "text-slate-500");
  }

  function starsHtml(rating, color) {
    var html = "";
    for (var index = 1; index <= 5; index += 1) {
      var fill = index <= rating ? color : "#e2e8f0";
      html += '<svg width="14" height="14" viewBox="0 0 24 24" fill="' + fill + '"><path d="M10.788 3.21c.448-1.077 1.976-1.077 2.424 0l2.082 5.006 5.404.434c1.164.093 1.636 1.545.749 2.305l-4.117 3.527 1.257 5.273c.271 1.136-.964 2.033-1.96 1.425L12 18.354 7.373 21.18c-.996.608-2.231-.29-1.96-1.425l1.257-5.273-4.117-3.527c-.887-.76-.415-2.212.749-2.305l5.404-.434 2.082-5.005Z"/></svg>';
    }
    return html;
  }

  // Escape review content before injecting it into the live preview so real
  // customer text stays safe even if it contains markup-like characters.
  function normalizeReview(review) {
    return {
      name: escapeHtml(review.name || "Anonymous"),
      rating: parseInt(review.rating || "0", 10),
      text: escapeHtml(review.text || ""),
      date: escapeHtml(review.date || ""),
    };
  }

  function render() {
    var previewReviews = reviewData.slice(0, Math.max(1, Math.min(state.maxReviews, reviewData.length))).map(normalizeReview);
    var background = state.theme === "dark" ? "#1e293b" : "#ffffff";
    var text = state.theme === "dark" ? "#f1f5f9" : "#1a1a2e";
    var subtext = state.theme === "dark" ? "#94a3b8" : "#6b7280";
    var border = state.theme === "dark" ? "#334155" : "#e2e8f0";
    var card = state.theme === "dark" ? "#0f172a" : "#f8fafc";
    var radius = state.radius + "px";
    var html = "";

    if (state.type === "badge") {
      html =
        '<div style="display:inline-flex;align-items:center;gap:12px;padding:16px 24px;background:' +
        background +
        ";border:1px solid " +
        border +
        ";border-radius:" +
        radius +
        ';font-family:Inter,system-ui,sans-serif;">' +
        '<div style="display:flex;flex-direction:column;align-items:center;">' +
        '<span style="font-size:28px;font-weight:800;color:' +
        state.accent +
        ';">' +
        average +
        "</span>" +
        (state.showStars
          ? '<div style="display:flex;gap:2px;margin-top:4px;">' + starsHtml(Math.round(parseFloat(average)), state.accent) + "</div>"
          : "") +
        "</div>" +
        '<div style="width:1px;height:40px;background:' +
        border +
        ';"></div>' +
        "<div>" +
        '<p style="font-size:14px;font-weight:600;color:' +
        text +
        ';">' +
        total +
        " Reviews</p>" +
        (state.showBadge
          ? '<p style="font-size:11px;color:' + subtext + ';margin-top:2px;">Powered by MyNaijaGuide</p>'
          : "") +
        "</div></div>";
    } else if (state.type === "carousel") {
      var review = previewReviews[0];
      html =
        '<div style="width:100%;max-width:400px;font-family:Inter,system-ui,sans-serif;">' +
        '<div style="display:flex;align-items:center;gap:8px;margin-bottom:16px;">' +
        '<span style="font-size:20px;font-weight:700;color:' +
        text +
        ';">' +
        average +
        "</span>" +
        (state.showStars ? '<div style="display:flex;gap:2px;">' + starsHtml(Math.round(parseFloat(average)), state.accent) + "</div>" : "") +
        '<span style="font-size:12px;color:' +
        subtext +
        ';">(' +
        total +
        ")</span></div>" +
        '<div style="background:' +
        card +
        ";border:1px solid " +
        border +
        ";border-radius:" +
        radius +
        ';padding:20px;">' +
        '<div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;">' +
        '<div style="width:36px;height:36px;border-radius:50%;background:' +
        state.accent +
        '20;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:13px;color:' +
        state.accent +
        ';">' +
        review.name.charAt(0) +
        "</div>" +
        "<div><p style=\"font-size:13px;font-weight:600;color:" +
        text +
        ';\">' +
        review.name +
        "</p>" +
        (state.showDates ? '<p style="font-size:11px;color:' + subtext + ';">' + review.date + "</p>" : "") +
        "</div></div>" +
        (state.showStars ? '<div style="display:flex;gap:2px;margin-bottom:8px;">' + starsHtml(review.rating, state.accent) + "</div>" : "") +
        '<p style="font-size:13px;color:' +
        subtext +
        ';line-height:1.5;">' +
        review.text +
        "</p></div>" +
        '<div style="display:flex;justify-content:center;gap:6px;margin-top:12px;">' +
        '<span style="width:20px;height:4px;border-radius:2px;background:' +
        state.accent +
        ';"></span>' +
        '<span style="width:8px;height:4px;border-radius:2px;background:' +
        border +
        ';"></span>' +
        '<span style="width:8px;height:4px;border-radius:2px;background:' +
        border +
        ';"></span></div>' +
        (state.showBadge ? '<p style="text-align:center;font-size:11px;color:' + subtext + ';margin-top:12px;">Powered by MyNaijaGuide</p>' : "") +
        "</div>";
    } else {
      html =
        '<div style="width:100%;font-family:Inter,system-ui,sans-serif;">' +
        '<div style="display:flex;align-items:center;gap:8px;margin-bottom:16px;">' +
        '<span style="font-size:20px;font-weight:700;color:' +
        text +
        ';">' +
        average +
        "</span>" +
        (state.showStars ? '<div style="display:flex;gap:2px;">' + starsHtml(Math.round(parseFloat(average)), state.accent) + "</div>" : "") +
        '<span style="font-size:12px;color:' +
        subtext +
        ';">(' +
        total +
        ' reviews)</span></div>' +
        '<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">';

      previewReviews.slice(0, 4).forEach(function (review) {
        html +=
          '<div style="background:' +
          card +
          ";border:1px solid " +
          border +
          ";border-radius:" +
          radius +
          ';padding:16px;">' +
          '<div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">' +
          '<div style="width:32px;height:32px;border-radius:50%;background:' +
          state.accent +
          '20;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:12px;color:' +
          state.accent +
          ';">' +
          review.name.charAt(0) +
          "</div>" +
          "<div><p style=\"font-size:12px;font-weight:600;color:" +
          text +
          ';\">' +
          review.name +
          "</p>" +
          (state.showDates ? '<p style="font-size:10px;color:' + subtext + ';">' + review.date + "</p>" : "") +
          "</div></div>" +
          (state.showStars ? '<div style="display:flex;gap:1px;margin-bottom:6px;">' + starsHtml(review.rating, state.accent) + "</div>" : "") +
          '<p style="font-size:12px;color:' +
          subtext +
          ';line-height:1.4;">' +
          review.text +
          "</p></div>";
      });

      html += "</div>";
      if (state.showBadge) {
        html += '<p style="text-align:center;font-size:11px;color:' + subtext + ';margin-top:14px;">Powered by MyNaijaGuide</p>';
      }
      html += "</div>";
    }

    preview.innerHTML = html;
    updateEmbed();
  }

  function updateEmbed() {
    var attrs =
      'data-slug="' +
      slug +
      '" data-type="' +
      state.type +
      '" data-theme="' +
      state.theme +
      '" data-accent="' +
      state.accent +
      '" data-max="' +
      state.maxReviews +
      '" data-stars="' +
      state.showStars +
      '" data-dates="' +
      state.showDates +
      '" data-badge="' +
      state.showBadge +
      '" data-radius="' +
      state.radius +
      '"';

    embedCode.textContent =
      "<!-- MyNaijaGuide Review Widget -->\n" +
      '<div id="mng-reviews" ' +
      attrs +
      "></div>\n" +
      '<script src="' +
      host +
      '/static/js/widget.js"><\/script>';
  }

  document.querySelectorAll(".widget-type-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      activateGroup(".widget-type-btn", button);
      state.type = button.dataset.type;
      render();
    });
  });

  document.querySelectorAll(".theme-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      activateGroup(".theme-btn", button);
      state.theme = button.dataset.theme;
      render();
    });
  });

  var accentInput = document.getElementById("accent-color");
  var accentHex = document.getElementById("accent-hex");
  accentInput.addEventListener("input", function () {
    state.accent = accentInput.value;
    accentHex.value = accentInput.value;
    render();
  });
  accentHex.addEventListener("input", function () {
    if (/^#[0-9a-fA-F]{6}$/.test(accentHex.value)) {
      state.accent = accentHex.value;
      accentInput.value = accentHex.value;
      render();
    }
  });

  document.querySelectorAll(".max-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      activateGroup(".max-btn", button);
      state.maxReviews = parseInt(button.dataset.max, 10);
      render();
    });
  });

  document.getElementById("show-stars").addEventListener("change", function (event) {
    state.showStars = event.target.checked;
    render();
  });
  document.getElementById("show-dates").addEventListener("change", function (event) {
    state.showDates = event.target.checked;
    render();
  });
  document.getElementById("show-badge").addEventListener("change", function (event) {
    state.showBadge = event.target.checked;
    render();
  });

  document.querySelectorAll(".radius-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      activateGroup(".radius-btn", button);
      state.radius = parseInt(button.dataset.radius, 10);
      render();
    });
  });

  copyButton.addEventListener("click", function () {
    copyText(embedCode.textContent).then(function () {
      var icon = copyButton.querySelector(".copy-icon");
      var text = copyButton.querySelector(".copy-text");

      text.textContent = "Copied!";
      icon.innerHTML = '<path stroke-linecap="round" stroke-linejoin="round" d="m4.5 12.75 6 6 9-13.5"/>';
      copyButton.classList.remove("bg-dash", "hover:bg-dash-hover");
      copyButton.classList.add("bg-emerald-600");

      setTimeout(function () {
        text.textContent = "Copy Code";
        icon.innerHTML =
          '<path stroke-linecap="round" stroke-linejoin="round" d="M15.666 3.888A2.25 2.25 0 0 0 13.5 2.25h-3c-1.03 0-1.9.693-2.166 1.638m7.332 0c.055.194.084.4.084.612v0a.75.75 0 0 1-.75.75H9.75a.75.75 0 0 1-.75-.75v0c0-.212.03-.418.084-.612m7.332 0c.646.049 1.288.11 1.927.184 1.1.128 1.907 1.077 1.907 2.185V19.5a2.25 2.25 0 0 1-2.25 2.25H6.75A2.25 2.25 0 0 1 4.5 19.5V6.257c0-1.108.806-2.057 1.907-2.185a48.208 48.208 0 0 1 1.927-.184"/>';
        copyButton.classList.remove("bg-emerald-600");
        copyButton.classList.add("bg-dash", "hover:bg-dash-hover");
      }, 2000);
    });
  });

  render();
})();
