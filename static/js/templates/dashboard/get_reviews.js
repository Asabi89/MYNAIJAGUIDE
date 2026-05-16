// Get Reviews page behavior for link copying, input mode tabs, and CSV ingestion.
(function () {
  var copyButton = document.getElementById("copy-link-btn");
  var linkUrl = document.getElementById("review-link-url");

  function showCopySuccess() {
    var icon = copyButton.querySelector(".copy-icon");
    var text = copyButton.querySelector(".copy-text");

    icon.innerHTML = '<path stroke-linecap="round" stroke-linejoin="round" d="m4.5 12.75 6 6 9-13.5"/>';
    text.textContent = "Copied!";
    copyButton.classList.remove("bg-dash", "hover:bg-dash-hover");
    copyButton.classList.add("bg-emerald-600");

    window.setTimeout(function () {
      icon.innerHTML = '<path stroke-linecap="round" stroke-linejoin="round" d="M15.666 3.888A2.25 2.25 0 0 0 13.5 2.25h-3c-1.03 0-1.9.693-2.166 1.638m7.332 0c.055.194.084.4.084.612v0a.75.75 0 0 1-.75.75H9.75a.75.75 0 0 1-.75-.75v0c0-.212.03-.418.084-.612m7.332 0c.646.049 1.288.11 1.927.184 1.1.128 1.907 1.077 1.907 2.185V19.5a2.25 2.25 0 0 1-2.25 2.25H6.75A2.25 2.25 0 0 1 4.5 19.5V6.257c0-1.108.806-2.057 1.907-2.185a48.208 48.208 0 0 1 1.927-.184"/>';
      text.textContent = "Copy Link";
      copyButton.classList.remove("bg-emerald-600");
      copyButton.classList.add("bg-dash", "hover:bg-dash-hover");
    }, 2000);
  }

  if (copyButton && linkUrl) {
    copyButton.addEventListener("click", function () {
      var url = linkUrl.textContent.trim();

      function fallbackCopy() {
        var textArea = document.createElement("textarea");
        textArea.value = url;
        textArea.style.position = "fixed";
        textArea.style.left = "-9999px";
        document.body.appendChild(textArea);
        textArea.select();
        document.execCommand("copy");
        document.body.removeChild(textArea);
        showCopySuccess();
      }

      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(showCopySuccess).catch(fallbackCopy);
      } else {
        fallbackCopy();
      }
    });
  }

  var tabManual = document.getElementById("tab-manual");
  var tabCsv = document.getElementById("tab-csv");
  var panelManual = document.getElementById("panel-manual");
  var panelCsv = document.getElementById("panel-csv");
  var textarea = document.getElementById("emails-textarea");

  function switchTab(activeTab) {
    if (!tabManual || !tabCsv || !panelManual || !panelCsv) {
      return;
    }

    var manualActive = activeTab === "manual";
    tabManual.classList.toggle("bg-white", manualActive);
    tabManual.classList.toggle("text-ink", manualActive);
    tabManual.classList.toggle("shadow-sm", manualActive);
    tabManual.classList.toggle("text-slate-500", !manualActive);

    tabCsv.classList.toggle("bg-white", !manualActive);
    tabCsv.classList.toggle("text-ink", !manualActive);
    tabCsv.classList.toggle("shadow-sm", !manualActive);
    tabCsv.classList.toggle("text-slate-500", manualActive);

    panelManual.classList.toggle("hidden", !manualActive);
    panelCsv.classList.toggle("hidden", manualActive);
  }

  if (tabManual && tabCsv) {
    tabManual.addEventListener("click", function () {
      switchTab("manual");
    });
    tabCsv.addEventListener("click", function () {
      switchTab("csv");
    });
  }

  var fileInput = document.getElementById("csv-file-input");
  var dropzone = document.getElementById("csv-dropzone");
  var placeholder = document.getElementById("csv-placeholder");
  var loaded = document.getElementById("csv-loaded");
  var filenameElement = document.getElementById("csv-filename");
  var countElement = document.getElementById("csv-count");
  var removeButton = document.getElementById("csv-remove");

  function parseCsv(text) {
    var lines = text.trim().split(/\r?\n/);
    if (lines.length < 2) {
      return [];
    }

    var headers = lines[0]
      .split(",")
      .map(function (header) {
        return header.trim().replace(/^["']|["']$/g, "").toLowerCase();
      });

    var emailIndex = headers.findIndex(function (header) {
      return header === "email" || header === "e-mail" || header === "email address" || header === "emailaddress";
    });

    if (emailIndex === -1) {
      emailIndex = headers.findIndex(function (header) {
        return header.indexOf("email") !== -1 || header.indexOf("mail") !== -1;
      });
    }

    if (emailIndex === -1) {
      emailIndex = 0;
    }

    var emails = [];
    for (var row = 1; row < lines.length; row += 1) {
      var columns = lines[row].split(",");
      if (!columns[emailIndex]) {
        continue;
      }

      var email = columns[emailIndex].trim().replace(/^["']|["']$/g, "");
      if (email && email.indexOf("@") !== -1) {
        emails.push(email);
      }
    }

    return emails.slice(0, 50);
  }

  function handleFile(file) {
    if (!file || !file.name.endsWith(".csv")) {
      window.alert("Please upload a .csv file");
      return;
    }

    var reader = new FileReader();
    reader.onload = function (event) {
      var emails = parseCsv(event.target.result);
      if (!emails.length) {
        window.alert('No valid emails found in the CSV. Make sure it has an "email" column.');
        return;
      }

      textarea.value = emails.join("\n");
      filenameElement.textContent = file.name;
      countElement.textContent = emails.length + " email" + (emails.length !== 1 ? "s" : "") + " loaded";
      placeholder.classList.add("hidden");
      loaded.classList.remove("hidden");
    };
    reader.readAsText(file);
  }

  function resetCsv() {
    fileInput.value = "";
    textarea.value = "";
    placeholder.classList.remove("hidden");
    loaded.classList.add("hidden");
  }

  if (fileInput) {
    fileInput.addEventListener("change", function () {
      if (fileInput.files[0]) {
        handleFile(fileInput.files[0]);
      }
    });
  }

  if (removeButton) {
    removeButton.addEventListener("click", function (event) {
      event.preventDefault();
      event.stopPropagation();
      resetCsv();
    });
  }

  if (dropzone) {
    dropzone.addEventListener("dragover", function (event) {
      event.preventDefault();
      dropzone.classList.add("border-dash", "bg-dash-50/30");
    });

    dropzone.addEventListener("dragleave", function (event) {
      event.preventDefault();
      dropzone.classList.remove("border-dash", "bg-dash-50/30");
    });

    dropzone.addEventListener("drop", function (event) {
      event.preventDefault();
      dropzone.classList.remove("border-dash", "bg-dash-50/30");
      if (event.dataTransfer.files[0]) {
        handleFile(event.dataTransfer.files[0]);
      }
    });
  }
})();
