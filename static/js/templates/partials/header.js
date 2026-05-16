// Public header behavior for the mobile menu, user dropdown, and scroll shadow.
(function () {
  var header = document.getElementById("site-header");
  var menuBtn = document.getElementById("mobile-menu-btn");
  var menu = document.getElementById("mobile-menu");
  var hamburger = document.getElementById("hamburger-icon");
  var closeIcon = document.getElementById("close-icon");

  if (!header || !menuBtn || !menu || !hamburger || !closeIcon) {
    return;
  }

  function closeMenu() {
    menu.classList.add("hidden");
    hamburger.classList.remove("hidden");
    closeIcon.classList.add("hidden");
  }

  menuBtn.addEventListener("click", function () {
    if (menu.classList.contains("hidden")) {
      menu.classList.remove("hidden");
      hamburger.classList.add("hidden");
      closeIcon.classList.remove("hidden");
      return;
    }

    closeMenu();
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      closeMenu();
    }
  });

  var dropdownButton = document.getElementById("user-dropdown-btn");
  var dropdownMenu = document.getElementById("user-dropdown-menu");
  var dropdownChevron = document.getElementById("dropdown-chevron");

  function closeDropdown() {
    if (!dropdownMenu || !dropdownChevron) {
      return;
    }

    dropdownMenu.classList.add("opacity-0", "translate-y-2");
    dropdownMenu.classList.remove("opacity-100", "translate-y-0");
    dropdownMenu.style.pointerEvents = "none";
    dropdownChevron.classList.remove("rotate-180");
    window.setTimeout(function () {
      dropdownMenu.classList.add("hidden");
    }, 200);
  }

  if (dropdownButton && dropdownMenu && dropdownChevron) {
    dropdownButton.addEventListener("click", function (event) {
      event.stopPropagation();
      var isHidden = dropdownMenu.classList.contains("hidden");

      if (isHidden) {
        dropdownMenu.classList.remove("hidden");
        window.setTimeout(function () {
          dropdownMenu.classList.remove("opacity-0", "translate-y-2");
          dropdownMenu.classList.add("opacity-100", "translate-y-0");
          dropdownMenu.style.pointerEvents = "auto";
        }, 10);
        dropdownChevron.classList.add("rotate-180");
        return;
      }

      closeDropdown();
    });

    document.addEventListener("click", function (event) {
      var wrapper = document.getElementById("user-dropdown-wrapper");
      if (wrapper && !wrapper.contains(event.target)) {
        closeDropdown();
      }
    });
  }

  window.addEventListener(
    "scroll",
    function () {
      if (window.scrollY > 5) {
        header.classList.add("shadow-md", "shadow-slate-900/[0.04]");
      } else {
        header.classList.remove("shadow-md", "shadow-slate-900/[0.04]");
      }
    },
    { passive: true }
  );
})();
