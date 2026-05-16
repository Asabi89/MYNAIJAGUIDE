// Cookie consent banner and modal preference flow.
(function () {
  var banner = document.getElementById("cookie-banner");
  var modal = document.getElementById("cookie-modal");
  if (!banner || !modal) {
    return;
  }

  var state = {
    analytics: false,
    marketing: false,
    visible: !localStorage.getItem("mng_cookie_consent"),
  };

  function setToggle(id, enabled) {
    state[id] = enabled;

    var toggle = document.getElementById("toggle-" + id);
    if (!toggle) {
      return;
    }

    toggle.style.background = enabled ? "#16a34a" : "#cbd5e1";
    toggle.querySelector("span").style.transform = enabled ? "translateX(18px)" : "translateX(0)";
  }

  function wireToggle(id) {
    var toggle = document.getElementById("toggle-" + id);
    var row = document.getElementById("row-" + id);
    if (!toggle || !row) {
      return;
    }

    toggle.addEventListener("click", function (event) {
      event.stopPropagation();
      setToggle(id, !state[id]);
    });

    row.addEventListener("click", function () {
      setToggle(id, !state[id]);
    });
  }

  function hideModal() {
    modal.style.display = "none";
  }

  function save(consent) {
    localStorage.setItem("mng_cookie_consent", JSON.stringify(consent));
    localStorage.setItem("mng_cookie_consent_date", new Date().toISOString());
    state.visible = false;

    if (mobileQuery.matches) {
      banner.style.transform = "translateY(120%)";
    } else {
      banner.style.transform = "translateX(-360px)";
    }

    window.setTimeout(function () {
      banner.style.display = "none";
    }, 500);

    hideModal();
  }

  function openModal() {
    var saved = localStorage.getItem("mng_cookie_consent");
    if (saved) {
      var parsed = JSON.parse(saved);
      setToggle("analytics", !!parsed.analytics);
      setToggle("marketing", !!parsed.marketing);
    }
    modal.style.display = "flex";
  }

  function applyBannerLayout(query) {
    if (query.matches) {
      banner.style.width = "auto";
      banner.style.right = "16px";
      banner.style.left = "16px";
      banner.style.bottom = "16px";
      banner.style.transform = state.visible ? "translateY(0)" : "translateY(120%)";
      return;
    }

    banner.style.width = "320px";
    banner.style.right = "";
    banner.style.left = "24px";
    banner.style.bottom = "24px";
    banner.style.transform = state.visible ? "translateX(0)" : "translateX(-360px)";
  }

  wireToggle("analytics");
  wireToggle("marketing");

  var mobileQuery = window.matchMedia("(max-width:640px)");
  mobileQuery.addEventListener("change", applyBannerLayout);
  applyBannerLayout(mobileQuery);

  if (state.visible) {
    banner.style.display = "block";
    window.setTimeout(function () {
      applyBannerLayout(mobileQuery);
    }, 50);
  }

  var acceptAll = document.getElementById("cookie-accept-all");
  var rejectAll = document.getElementById("cookie-reject");
  var manageBtn = document.getElementById("cookie-manage-btn");
  var modalClose = document.getElementById("cookie-modal-close");
  var modalBackdrop = document.getElementById("cookie-modal-backdrop");
  var modalReject = document.getElementById("cookie-modal-reject");
  var modalSave = document.getElementById("cookie-modal-save");

  if (acceptAll) {
    acceptAll.addEventListener("click", function () {
      save({ necessary: true, analytics: true, marketing: true });
    });
  }

  if (rejectAll) {
    rejectAll.addEventListener("click", function () {
      save({ necessary: true, analytics: false, marketing: false });
    });
  }

  if (manageBtn) {
    manageBtn.addEventListener("click", openModal);
  }

  if (modalClose) {
    modalClose.addEventListener("click", hideModal);
  }

  if (modalBackdrop) {
    modalBackdrop.addEventListener("click", hideModal);
  }

  if (modalReject) {
    modalReject.addEventListener("click", function () {
      save({ necessary: true, analytics: false, marketing: false });
    });
  }

  if (modalSave) {
    modalSave.addEventListener("click", function () {
      save({ necessary: true, analytics: state.analytics, marketing: state.marketing });
    });
  }
})();
