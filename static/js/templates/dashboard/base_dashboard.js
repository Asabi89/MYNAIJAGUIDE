// Dashboard shell behavior for mobile navigation, desktop collapse, and flash messages.
(function () {
  var flashMessages = document.getElementById("flash-messages");
  if (flashMessages) {
    window.setTimeout(function () {
      flashMessages.style.display = "none";
    }, 6000);
  }

  var sidebar = document.getElementById("sidebar");
  var overlay = document.getElementById("sidebarOverlay");
  var toggleBtn = document.getElementById("sidebarToggle");
  var iconOpen = document.getElementById("toggleIconOpen");
  var iconClose = document.getElementById("toggleIconClose");
  var mainContent = document.getElementById("mainContent");
  var desktopBtn = document.getElementById("desktopSidebarToggle");
  var collapseIcon = document.getElementById("desktopCollapseIcon");

  if (!sidebar || !overlay || !toggleBtn || !iconOpen || !iconClose || !mainContent || !desktopBtn || !collapseIcon) {
    return;
  }

  function openMobile() {
    sidebar.classList.remove("-translate-x-full");
    sidebar.classList.add("translate-x-0");
    overlay.classList.remove("opacity-0", "pointer-events-none");
    overlay.classList.add("opacity-100", "pointer-events-auto");
    iconOpen.classList.add("hidden");
    iconClose.classList.remove("hidden");
    document.body.style.overflow = "hidden";
  }

  function closeMobile() {
    sidebar.classList.remove("translate-x-0");
    sidebar.classList.add("-translate-x-full");
    overlay.classList.remove("opacity-100", "pointer-events-auto");
    overlay.classList.add("opacity-0", "pointer-events-none");
    iconOpen.classList.remove("hidden");
    iconClose.classList.add("hidden");
    document.body.style.overflow = "";
  }

  toggleBtn.addEventListener("click", function () {
    if (sidebar.classList.contains("-translate-x-full")) {
      openMobile();
      return;
    }

    closeMobile();
  });

  overlay.addEventListener("click", closeMobile);
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      closeMobile();
    }
  });

  var storageKey = "mng_sidebar_collapsed";
  var isCollapsed = localStorage.getItem(storageKey) === "1";

  function applyDesktopState(collapsed) {
    isCollapsed = collapsed;
    sidebar.dataset.collapsed = collapsed;
    localStorage.setItem(storageKey, collapsed ? "1" : "0");

    if (collapsed) {
      sidebar.style.transform = "translateX(-100%)";
      mainContent.style.marginLeft = "0px";
      desktopBtn.style.left = "12px";
      collapseIcon.style.transform = "rotate(180deg)";
      return;
    }

    sidebar.style.transform = "";
    mainContent.style.marginLeft = "";
    desktopBtn.style.left = "242px";
    collapseIcon.style.transform = "";
  }

  if (window.innerWidth >= 1024 && isCollapsed) {
    applyDesktopState(true);
  }

  desktopBtn.addEventListener("click", function () {
    applyDesktopState(!isCollapsed);
  });

  window.addEventListener("resize", function () {
    if (window.innerWidth < 1024) {
      sidebar.style.transform = "";
      mainContent.style.marginLeft = "";
    } else if (isCollapsed) {
      applyDesktopState(true);
    }
  });
})();
