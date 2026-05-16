(function () {
  var app = document.getElementById("qr-code-app");
  if (!app || typeof qrcode === "undefined") {
    return;
  }

  var reviewUrl = app.dataset.reviewUrl || "";
  var state = { fg: "#1e293b", bg: "#ffffff", boxSize: 10, border: 4 };
  var canvas = document.getElementById("qr-canvas");
  var fgColor = document.getElementById("fg-color");
  var fgHex = document.getElementById("fg-hex");
  var bgColor = document.getElementById("bg-color");
  var bgHex = document.getElementById("bg-hex");
  var copyButton = document.getElementById("copy-url-btn");

  function activateGroup(selector, activeEl) {
    document.querySelectorAll(selector).forEach(function (button) {
      button.classList.remove("active", "border-dash", "bg-dash/5", "text-dash");
      button.classList.add("border-slate-200", "text-slate-500");
    });

    activeEl.classList.add("active", "border-dash", "bg-dash/5", "text-dash");
    activeEl.classList.remove("border-slate-200", "text-slate-500");
  }

  function syncForm() {
    document.getElementById("form-fg-color").value = state.fg;
    document.getElementById("form-bg-color").value = state.bg;
    document.getElementById("form-box-size").value = state.boxSize;
    document.getElementById("form-border").value = state.border;
  }

  function isHexColor(value) {
    return /^#[0-9a-fA-F]{6}$/.test(value);
  }

  function render() {
    var qr = qrcode(0, "M");
    qr.addData(reviewUrl);
    qr.make();

    var moduleCount = qr.getModuleCount();
    var totalSize = (moduleCount + state.border * 2) * state.boxSize;
    var context = canvas.getContext("2d");

    canvas.width = totalSize;
    canvas.height = totalSize;

    context.fillStyle = state.bg;
    context.fillRect(0, 0, totalSize, totalSize);
    context.fillStyle = state.fg;

    for (var row = 0; row < moduleCount; row += 1) {
      for (var col = 0; col < moduleCount; col += 1) {
        if (qr.isDark(row, col)) {
          context.fillRect(
            (col + state.border) * state.boxSize,
            (row + state.border) * state.boxSize,
            state.boxSize,
            state.boxSize
          );
        }
      }
    }

    var displaySize = Math.min(280, totalSize);
    canvas.style.width = displaySize + "px";
    canvas.style.height = displaySize + "px";
    canvas.style.imageRendering = "pixelated";
    syncForm();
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

  fgColor.addEventListener("input", function () {
    state.fg = fgColor.value;
    fgHex.value = fgColor.value;
    render();
  });

  fgHex.addEventListener("input", function () {
    if (isHexColor(fgHex.value)) {
      state.fg = fgHex.value;
      fgColor.value = fgHex.value;
      render();
    }
  });

  bgColor.addEventListener("input", function () {
    state.bg = bgColor.value;
    bgHex.value = bgColor.value;
    render();
  });

  bgHex.addEventListener("input", function () {
    if (isHexColor(bgHex.value)) {
      state.bg = bgHex.value;
      bgColor.value = bgHex.value;
      render();
    }
  });

  // Keep the visual button groups in sync with the internal state.
  document.querySelectorAll(".size-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      activateGroup(".size-btn", button);
      state.boxSize = parseInt(button.dataset.size, 10);
      render();
    });
  });

  document.querySelectorAll(".border-btn").forEach(function (button) {
    button.addEventListener("click", function () {
      activateGroup(".border-btn", button);
      state.border = parseInt(button.dataset.border, 10);
      render();
    });
  });

  copyButton.addEventListener("click", function () {
    var urlInput = document.getElementById("review-url-input");

    copyText(urlInput.value).then(function () {
      var icon = copyButton.querySelector(".copy-url-icon");
      var text = copyButton.querySelector(".copy-url-text");

      text.textContent = "Copied!";
      icon.innerHTML = '<path stroke-linecap="round" stroke-linejoin="round" d="m4.5 12.75 6 6 9-13.5"/>';
      copyButton.classList.remove("bg-dash", "hover:bg-dash-hover");
      copyButton.classList.add("bg-emerald-600");

      setTimeout(function () {
        text.textContent = "Copy";
        icon.innerHTML =
          '<path stroke-linecap="round" stroke-linejoin="round" d="M15.666 3.888A2.25 2.25 0 0 0 13.5 2.25h-3c-1.03 0-1.9.693-2.166 1.638m7.332 0c.055.194.084.4.084.612v0a.75.75 0 0 1-.75.75H9.75a.75.75 0 0 1-.75-.75v0c0-.212.03-.418.084-.612m7.332 0c.646.049 1.288.11 1.927.184 1.1.128 1.907 1.077 1.907 2.185V19.5a2.25 2.25 0 0 1-2.25 2.25H6.75A2.25 2.25 0 0 1 4.5 19.5V6.257c0-1.108.806-2.057 1.907-2.185a48.208 48.208 0 0 1 1.927-.184"/>';
        copyButton.classList.remove("bg-emerald-600");
        copyButton.classList.add("bg-dash", "hover:bg-dash-hover");
      }, 2000);
    });
  });

  render();
})();
