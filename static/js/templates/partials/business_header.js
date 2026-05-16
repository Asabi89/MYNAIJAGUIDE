// Business landing header behavior for the mobile sidebar, desktop mega menus, and accordions.
(function () {
  var header = document.getElementById("biz-header");
  var menuBtn = document.getElementById("biz-mobile-menu-btn");
  var sidebar = document.getElementById("biz-sidebar");
  var backdrop = document.getElementById("biz-sidebar-backdrop");
  var closeBtn = document.getElementById("biz-sidebar-close");

  if (!header || !menuBtn || !sidebar || !backdrop || !closeBtn) {
    return;
  }

  function openSidebar() {
    sidebar.classList.remove("translate-x-full");
    sidebar.classList.add("translate-x-0");
    backdrop.classList.remove("opacity-0", "pointer-events-none");
    backdrop.classList.add("opacity-100", "pointer-events-auto");
    document.body.style.overflow = "hidden";
  }

  function closeSidebar() {
    sidebar.classList.remove("translate-x-0");
    sidebar.classList.add("translate-x-full");
    backdrop.classList.remove("opacity-100", "pointer-events-auto");
    backdrop.classList.add("opacity-0", "pointer-events-none");
    document.body.style.overflow = "";
  }

  menuBtn.addEventListener("click", openSidebar);
  closeBtn.addEventListener("click", closeSidebar);
  backdrop.addEventListener("click", closeSidebar);

  sidebar.querySelectorAll("a[href^='#']").forEach(function (link) {
    link.addEventListener("click", closeSidebar);
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      closeSidebar();
    }
  });

  window.addEventListener(
    "scroll",
    function () {
      if (window.scrollY > 10) {
        header.classList.add("shadow-lg", "shadow-black/10");
        header.classList.remove("bg-ink/90");
        header.classList.add("bg-ink");
      } else {
        header.classList.remove("shadow-lg", "shadow-black/10");
        header.classList.remove("bg-ink");
        header.classList.add("bg-ink/90");
      }
    },
    { passive: true }
  );

  var megaPanels = document.querySelectorAll(".mega-panel");
  var megaTriggers = document.querySelectorAll("[data-mega]");
  var megaTimeout;

  function closeAllMega() {
    megaPanels.forEach(function (panel) {
      panel.classList.remove("active");
    });
  }

  megaTriggers.forEach(function (trigger) {
    var panelId = trigger.getAttribute("data-mega");
    var panel = trigger.querySelector('[data-panel="' + panelId + '"]');

    trigger.addEventListener("mouseenter", function () {
      clearTimeout(megaTimeout);
      closeAllMega();
      if (panel) {
        panel.classList.add("active");
      }
    });

    trigger.addEventListener("mouseleave", function () {
      megaTimeout = window.setTimeout(function () {
        if (panel) {
          panel.classList.remove("active");
        }
      }, 150);
    });
  });

  document.addEventListener("click", function (event) {
    if (!event.target.closest("[data-mega]")) {
      closeAllMega();
    }
  });

  sidebar.querySelectorAll(".sidebar-accordion-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      var content = button.nextElementSibling;
      var chevron = button.querySelector("svg:last-child");
      var isOpen = content.classList.contains("open");

      sidebar.querySelectorAll(".sidebar-accordion-content").forEach(function (item) {
        item.classList.remove("open");
      });
      sidebar.querySelectorAll(".sidebar-accordion-btn svg:last-child").forEach(function (icon) {
        icon.classList.remove("rotate-180");
      });

      if (!isOpen) {
        content.classList.add("open");
        if (chevron) {
          chevron.classList.add("rotate-180");
        }
      }
    });
  });
})();
