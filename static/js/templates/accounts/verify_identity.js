(function () {
  var idDropzone = document.getElementById("id-dropzone");
  var idFileInput = document.getElementById("id-file-input");
  var idBrowseBtn = document.getElementById("id-browse-btn");
  var idPreview = document.getElementById("id-preview");
  var idFilename = document.getElementById("id-filename");
  var idFilesize = document.getElementById("id-filesize");
  var idThumb = document.getElementById("id-thumb");
  var idRemoveBtn = document.getElementById("id-remove-btn");

  var selfieDropzone = document.getElementById("selfie-dropzone");
  var selfieFileInput = document.getElementById("selfie-file-input");
  var selfiePreview = document.getElementById("selfie-preview");
  var selfiePreviewImg = document.getElementById("selfie-preview-img");
  var selfieRemoveBtn = document.getElementById("selfie-remove-btn");
  var selfieRetakeBtn = document.getElementById("selfie-retake-btn");

  var cameraBtn = document.getElementById("camera-btn");
  var cameraContainer = document.getElementById("camera-container");
  var cameraVideo = document.getElementById("camera-video");
  var captureBtn = document.getElementById("capture-btn");
  var cameraCloseBtn = document.getElementById("camera-close-btn");

  var submitBtn = document.getElementById("submit-btn");
  var step1 = document.getElementById("step-1");
  var step2 = document.getElementById("step-2");
  var step3 = document.getElementById("step-3");
  var line12 = document.getElementById("line-1-2");
  var line23 = document.getElementById("line-2-3");

  if (!idDropzone || !selfieDropzone || !submitBtn) {
    return;
  }

  var maxBytes = 10 * 1024 * 1024;
  var hasId = false;
  var hasSelfie = false;
  var cameraStream = null;
  var previewUrls = {
    id: null,
    selfie: null,
  };

  function formatSize(bytes) {
    if (bytes < 1024) {
      return bytes + " B";
    }
    if (bytes < 1048576) {
      return (bytes / 1024).toFixed(1) + " KB";
    }
    return (bytes / 1048576).toFixed(1) + " MB";
  }

  function revokePreviewUrl(key) {
    if (previewUrls[key]) {
      URL.revokeObjectURL(previewUrls[key]);
      previewUrls[key] = null;
    }
  }

  function isValidHexFile(fileName, allowedExtensions) {
    var ext = fileName.toLowerCase().split(".").pop();
    return allowedExtensions.indexOf("." + ext) !== -1;
  }

  // Validate files before previewing them so we keep the client-side flow aligned
  // with the copy shown in the UI and the backend expectations.
  function validateFile(file, options) {
    if (!file) {
      return false;
    }

    if (file.size > options.maxBytes) {
      alert(options.label + " must be 10MB or smaller.");
      return false;
    }

    if (!isValidHexFile(file.name, options.allowedExtensions)) {
      alert(options.label + " must be one of: " + options.allowedExtensions.join(", ").toUpperCase());
      return false;
    }

    return true;
  }

  function setStepState(stepEl, isComplete, isActive) {
    var circle = stepEl.querySelector(".step-circle");
    var check = stepEl.querySelector(".step-check");
    var number = stepEl.querySelector(".step-number");
    var label = stepEl.querySelector("span:last-child");

    if (isComplete) {
      circle.className = "w-10 h-10 rounded-full bg-primary text-white flex items-center justify-center text-sm font-bold step-circle";
      check.classList.remove("hidden");
      number.classList.add("hidden");
      label.className = "text-xs font-medium text-ink mt-1.5";
      return;
    }

    if (isActive) {
      circle.className = "w-10 h-10 rounded-full bg-primary text-white flex items-center justify-center text-sm font-bold step-circle";
      check.classList.add("hidden");
      number.classList.remove("hidden");
      label.className = "text-xs font-medium text-ink mt-1.5";
      return;
    }

    circle.className = "w-10 h-10 rounded-full bg-slate-200 text-muted flex items-center justify-center text-sm font-bold step-circle";
    check.classList.add("hidden");
    number.classList.remove("hidden");
    label.className = "text-xs font-medium text-muted mt-1.5";
  }

  function updateSteps() {
    setStepState(step1, hasId, true);
    setStepState(step2, hasSelfie, hasId);
    setStepState(step3, false, hasId && hasSelfie);

    line12.className = hasId
      ? "w-16 sm:w-24 h-0.5 bg-primary mx-2 step-line"
      : "w-16 sm:w-24 h-0.5 bg-slate-200 mx-2 step-line";
    line23.className = hasSelfie
      ? "w-16 sm:w-24 h-0.5 bg-primary mx-2 step-line"
      : "w-16 sm:w-24 h-0.5 bg-slate-200 mx-2 step-line";

    submitBtn.disabled = !(hasId && hasSelfie);
  }

  function showIdFile(file) {
    if (
      !validateFile(file, {
        label: "ID document",
        maxBytes: maxBytes,
        allowedExtensions: [".png", ".jpg", ".jpeg", ".pdf"],
      })
    ) {
      idFileInput.value = "";
      return;
    }

    idFilename.textContent = file.name;
    idFilesize.textContent = formatSize(file.size);
    revokePreviewUrl("id");

    if (file.type.indexOf("image/") === 0) {
      var imageUrl = URL.createObjectURL(file);
      previewUrls.id = imageUrl;
      idThumb.innerHTML = '<img src="' + imageUrl + '" alt="" class="w-full h-full object-cover">';
    } else {
      idThumb.innerHTML =
        '<svg class="w-5 h-5 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5"><path stroke-linecap="round" stroke-linejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z"/></svg>';
    }

    idDropzone.classList.add("hidden");
    idPreview.classList.remove("hidden");
    hasId = true;
    updateSteps();
  }

  function clearIdFile() {
    revokePreviewUrl("id");
    idFileInput.value = "";
    idDropzone.classList.remove("hidden");
    idPreview.classList.add("hidden");
    idThumb.innerHTML =
      '<svg class="w-5 h-5 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5"><path stroke-linecap="round" stroke-linejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z"/></svg>';
    hasId = false;
    updateSteps();
  }

  function showSelfieFile(file) {
    if (
      !validateFile(file, {
        label: "Selfie",
        maxBytes: maxBytes,
        allowedExtensions: [".png", ".jpg", ".jpeg"],
      })
    ) {
      selfieFileInput.value = "";
      return;
    }

    revokePreviewUrl("selfie");
    previewUrls.selfie = URL.createObjectURL(file);
    selfiePreviewImg.src = previewUrls.selfie;
    selfiePreview.classList.remove("hidden");
    hasSelfie = true;
    updateSteps();
  }

  function clearSelfie() {
    revokePreviewUrl("selfie");
    selfieFileInput.value = "";
    selfiePreview.classList.add("hidden");
    selfiePreviewImg.removeAttribute("src");
    hasSelfie = false;
    stopCamera();
    updateSteps();
  }

  function stopCamera() {
    if (cameraStream) {
      cameraStream.getTracks().forEach(function (track) {
        track.stop();
      });
      cameraStream = null;
    }

    cameraVideo.srcObject = null;
    cameraContainer.classList.add("hidden");
  }

  function handleDropzoneDrag(dropzoneEl) {
    dropzoneEl.addEventListener("dragover", function (event) {
      event.preventDefault();
      dropzoneEl.classList.add("border-primary/40", "bg-primary/5");
    });

    dropzoneEl.addEventListener("dragleave", function () {
      dropzoneEl.classList.remove("border-primary/40", "bg-primary/5");
    });
  }

  handleDropzoneDrag(idDropzone);
  handleDropzoneDrag(selfieDropzone);

  idBrowseBtn.addEventListener("click", function () {
    idFileInput.click();
  });

  idDropzone.addEventListener("click", function (event) {
    if (event.target !== idBrowseBtn && !idBrowseBtn.contains(event.target)) {
      idFileInput.click();
    }
  });

  idDropzone.addEventListener("drop", function (event) {
    event.preventDefault();
    idDropzone.classList.remove("border-primary/40", "bg-primary/5");
    if (event.dataTransfer.files.length) {
      idFileInput.files = event.dataTransfer.files;
      showIdFile(event.dataTransfer.files[0]);
    }
  });

  idFileInput.addEventListener("change", function () {
    if (idFileInput.files.length) {
      showIdFile(idFileInput.files[0]);
    }
  });

  idRemoveBtn.addEventListener("click", clearIdFile);

  selfieDropzone.addEventListener("click", function () {
    selfieFileInput.click();
  });

  selfieDropzone.addEventListener("drop", function (event) {
    event.preventDefault();
    selfieDropzone.classList.remove("border-primary/40", "bg-primary/5");
    if (event.dataTransfer.files.length) {
      selfieFileInput.files = event.dataTransfer.files;
      showSelfieFile(event.dataTransfer.files[0]);
    }
  });

  selfieFileInput.addEventListener("change", function () {
    if (selfieFileInput.files.length) {
      showSelfieFile(selfieFileInput.files[0]);
    }
  });

  selfieRemoveBtn.addEventListener("click", clearSelfie);
  selfieRetakeBtn.addEventListener("click", clearSelfie);

  cameraBtn.addEventListener("click", function () {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      alert("Camera is not supported in this browser. Please upload a photo instead.");
      return;
    }

    navigator.mediaDevices
      .getUserMedia({
        video: {
          facingMode: "user",
          width: { ideal: 640 },
          height: { ideal: 480 },
        },
      })
      .then(function (stream) {
        cameraStream = stream;
        cameraVideo.srcObject = stream;
        cameraContainer.classList.remove("hidden");
      })
      .catch(function () {
        alert("Unable to access camera. Please check your permissions or upload a photo instead.");
      });
  });

  cameraCloseBtn.addEventListener("click", stopCamera);

  captureBtn.addEventListener("click", function () {
    if (!cameraVideo.videoWidth || !cameraVideo.videoHeight) {
      return;
    }

    var canvas = document.createElement("canvas");
    canvas.width = cameraVideo.videoWidth;
    canvas.height = cameraVideo.videoHeight;
    canvas.getContext("2d").drawImage(cameraVideo, 0, 0);

    canvas.toBlob(
      function (blob) {
        if (!blob) {
          return;
        }

        var file = new File([blob], "selfie.jpg", { type: "image/jpeg" });
        var dataTransfer = new DataTransfer();
        dataTransfer.items.add(file);
        selfieFileInput.files = dataTransfer.files;
        showSelfieFile(file);
        stopCamera();
      },
      "image/jpeg",
      0.9
    );
  });

  window.addEventListener("beforeunload", function () {
    stopCamera();
    revokePreviewUrl("id");
    revokePreviewUrl("selfie");
  });

  updateSteps();
})();
