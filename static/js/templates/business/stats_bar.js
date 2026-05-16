// Stats bar counts up once it enters the viewport.
(function () {
  var counters = document.querySelectorAll("[data-count]");
  if (!counters.length) {
    return;
  }

  function animateCounter(element) {
    var target = parseFloat(element.getAttribute("data-count"));
    var suffix = element.getAttribute("data-suffix") || "";
    var duration = 2000;
    var startTime = null;

    function easeOutCubic(progress) {
      return 1 - Math.pow(1 - progress, 3);
    }

    function step(timestamp) {
      if (!startTime) {
        startTime = timestamp;
      }

      var progress = Math.min((timestamp - startTime) / duration, 1);
      var current = Math.floor(easeOutCubic(progress) * target);
      element.textContent = current + suffix;

      if (progress < 1) {
        window.requestAnimationFrame(step);
      } else {
        element.textContent = target + suffix;
      }
    }

    window.requestAnimationFrame(step);
  }

  if ("IntersectionObserver" in window) {
    var triggered = false;
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting && !triggered) {
          triggered = true;
          counters.forEach(animateCounter);
          observer.disconnect();
        }
      });
    }, { threshold: 0.3 });

    counters.forEach(function (counter) {
      observer.observe(counter);
    });
    return;
  }

  counters.forEach(animateCounter);
})();
