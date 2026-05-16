(function () {
  var dataEl = document.getElementById("analytics-data");
  if (!dataEl || typeof Chart === "undefined") {
    return;
  }

  function parseJson(name, fallback) {
    try {
      return JSON.parse(dataEl.dataset[name] || JSON.stringify(fallback));
    } catch (error) {
      return fallback;
    }
  }

  var monthLabels = parseJson("monthLabels", []);
  var monthlyVolume = parseJson("monthlyVolume", []);
  var monthlyRatings = parseJson("monthlyRatings", []);
  var ratingDistribution = parseJson("ratingDistribution", {});
  var weekLabels = parseJson("weekLabels", []);
  var weeklyVolume = parseJson("weeklyVolume", []);
  var topKeywords = parseJson("topKeywords", []);
  var totalReviews = parseInt(dataEl.dataset.totalReviews || "0", 10);
  var averageRating = dataEl.dataset.avgRating || "0";
  var positiveCount = parseInt(dataEl.dataset.positiveCount || "0", 10);
  var neutralCount = parseInt(dataEl.dataset.neutralCount || "0", 10);
  var negativeCount = parseInt(dataEl.dataset.negativeCount || "0", 10);

  Chart.defaults.font.family = "'Inter', 'system-ui', 'sans-serif'";
  Chart.defaults.color = "#94a3b8";

  var DASH = "rgba(52, 84, 209, 1)";
  var DASH_LIGHT = "rgba(52, 84, 209, 0.15)";
  var DASH_80 = "rgba(52, 84, 209, 0.8)";

  var volumeCanvas = document.getElementById("volumeChart");
  if (volumeCanvas) {
    var volumeCtx = volumeCanvas.getContext("2d");
    var volumeGradient = volumeCtx.createLinearGradient(0, 0, 0, 300);
    volumeGradient.addColorStop(0, DASH_80);
    volumeGradient.addColorStop(1, "rgba(52, 84, 209, 0.4)");

    new Chart(volumeCtx, {
      type: "bar",
      data: {
        labels: monthLabels,
        datasets: [
          {
            label: "Reviews",
            data: monthlyVolume,
            backgroundColor: volumeGradient,
            hoverBackgroundColor: DASH,
            borderRadius: 6,
            borderSkipped: false,
            barThickness: 20,
            maxBarThickness: 28,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            backgroundColor: "#1e293b",
            titleFont: { weight: "600" },
            padding: 12,
            cornerRadius: 10,
            displayColors: false,
            callbacks: {
              label: function (context) {
                return context.parsed.y + " review" + (context.parsed.y !== 1 ? "s" : "");
              },
            },
          },
        },
        scales: {
          x: {
            grid: { display: false },
            border: { display: false },
            ticks: { font: { size: 11, weight: "500" } },
          },
          y: {
            beginAtZero: true,
            grid: { color: "#f1f5f9" },
            border: { display: false },
            ticks: { stepSize: 1, font: { size: 11 }, padding: 8 },
          },
        },
      },
    });
  }

  var hasSentimentData = positiveCount + neutralCount + negativeCount > 0;
  var sentimentCanvas = document.getElementById("sentimentDonut");
  if (sentimentCanvas) {
    new Chart(sentimentCanvas.getContext("2d"), {
      type: "doughnut",
      data: {
        labels: ["Positive (4-5★)", "Neutral (3★)", "Negative (1-2★)"],
        datasets: [
          {
            data: hasSentimentData ? [positiveCount, neutralCount, negativeCount] : [1],
            backgroundColor: hasSentimentData
              ? [DASH_80, "rgba(251,191,36,0.85)", "rgba(251,113,133,0.85)"]
              : ["#f1f5f9"],
            hoverBackgroundColor: hasSentimentData
              ? [DASH, "rgba(251,191,36,1)", "rgba(251,113,133,1)"]
              : ["#f1f5f9"],
            borderWidth: 0,
            spacing: 3,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "72%",
        plugins: {
          legend: { display: false },
          tooltip: {
            enabled: hasSentimentData,
            backgroundColor: "#1e293b",
            padding: 12,
            cornerRadius: 10,
            displayColors: true,
            boxPadding: 4,
            callbacks: {
              label: function (context) {
                var total = context.dataset.data.reduce(function (sum, value) {
                  return sum + value;
                }, 0);
                var percentage = total > 0 ? Math.round((context.parsed / total) * 100) : 0;
                return context.label + ": " + context.parsed + " (" + percentage + "%)";
              },
            },
          },
        },
      },
      plugins: [
        {
          id: "centerText",
          afterDraw: function (chart) {
            var ctx = chart.ctx;
            var width = chart.width;
            var height = chart.height;

            ctx.save();
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.font = "bold 24px Satoshi, Inter, sans-serif";
            ctx.fillStyle = "#1a1a2e";
            ctx.fillText(hasSentimentData ? averageRating : "—", width / 2, height / 2 - 6);
            ctx.font = "500 11px Inter, sans-serif";
            ctx.fillStyle = "#94a3b8";
            ctx.fillText(hasSentimentData ? "avg rating" : "no data", width / 2, height / 2 + 14);
            ctx.restore();
          },
        },
      ],
    });
  }

  var ratingTrendCanvas = document.getElementById("ratingTrendChart");
  if (ratingTrendCanvas) {
    var trendCtx = ratingTrendCanvas.getContext("2d");
    var trendGradient = trendCtx.createLinearGradient(0, 0, 0, 260);
    trendGradient.addColorStop(0, "rgba(251,191,36,0.15)");
    trendGradient.addColorStop(1, "rgba(251,191,36,0)");

    new Chart(trendCtx, {
      type: "line",
      data: {
        labels: monthLabels,
        datasets: [
          {
            label: "Avg Rating",
            data: monthlyRatings,
            borderColor: "rgba(251,191,36,1)",
            backgroundColor: trendGradient,
            fill: true,
            tension: 0.4,
            borderWidth: 2.5,
            pointRadius: 0,
            pointHoverRadius: 6,
            pointHoverBackgroundColor: "#fff",
            pointHoverBorderColor: "rgba(251,191,36,1)",
            pointHoverBorderWidth: 3,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            backgroundColor: "#1e293b",
            padding: 12,
            cornerRadius: 10,
            displayColors: false,
            callbacks: {
              label: function (context) {
                return "Avg: " + context.parsed.y + " / 5";
              },
            },
          },
        },
        scales: {
          x: {
            grid: { display: false },
            border: { display: false },
            ticks: { font: { size: 11, weight: "500" } },
          },
          y: {
            min: 0,
            max: 5,
            grid: { color: "#f1f5f9" },
            border: { display: false },
            ticks: { stepSize: 1, font: { size: 11 }, padding: 8 },
          },
        },
      },
    });
  }

  // Animate the rating breakdown once the DOM is ready instead of hard-coding widths.
  for (var star = 1; star <= 5; star += 1) {
    var countEl = document.querySelector('.dist-count[data-star="' + star + '"]');
    var barEl = document.querySelector('.dist-bar[data-star="' + star + '"]');
    var count = ratingDistribution[String(star)] || ratingDistribution[star] || 0;

    if (countEl) {
      countEl.textContent = count;
    }

    if (barEl && totalReviews > 0) {
      barEl.style.width = Math.round((count / totalReviews) * 100) + "%";
    }
  }

  var weeklyCanvas = document.getElementById("weeklyChart");
  if (weeklyCanvas) {
    var weeklyCtx = weeklyCanvas.getContext("2d");
    var weeklyGradient = weeklyCtx.createLinearGradient(0, 0, 0, 200);
    weeklyGradient.addColorStop(0, "rgba(16,185,129,0.15)");
    weeklyGradient.addColorStop(1, "rgba(16,185,129,0)");

    new Chart(weeklyCtx, {
      type: "line",
      data: {
        labels: weekLabels,
        datasets: [
          {
            label: "Reviews",
            data: weeklyVolume,
            borderColor: "rgba(16,185,129,1)",
            backgroundColor: weeklyGradient,
            fill: true,
            tension: 0.4,
            borderWidth: 2,
            pointRadius: 3,
            pointBackgroundColor: "#fff",
            pointBorderColor: "rgba(16,185,129,1)",
            pointBorderWidth: 2,
            pointHoverRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            backgroundColor: "#1e293b",
            padding: 10,
            cornerRadius: 8,
            displayColors: false,
            callbacks: {
              label: function (context) {
                return context.parsed.y + " review" + (context.parsed.y !== 1 ? "s" : "");
              },
            },
          },
        },
        scales: {
          x: {
            grid: { display: false },
            border: { display: false },
            ticks: { font: { size: 10 }, maxRotation: 45 },
          },
          y: {
            beginAtZero: true,
            grid: { color: "#f1f5f9" },
            border: { display: false },
            ticks: { stepSize: 1, font: { size: 10 } },
          },
        },
      },
    });
  }

  var keywordContainer = document.getElementById("keywords-container");
  var keywordEmpty = document.getElementById("keywords-empty");

  if (keywordContainer && keywordEmpty) {
    if (!topKeywords.length) {
      keywordEmpty.classList.remove("hidden");
    } else {
      var maxCount = topKeywords[0].count || 1;

      topKeywords.forEach(function (keyword) {
        var percentage = Math.round((keyword.count / maxCount) * 100);
        var row = document.createElement("div");
        row.className = "flex items-center gap-3";
        row.innerHTML =
          '<span class="text-[13px] font-medium text-ink w-20 truncate">' +
          keyword.word +
          "</span>" +
          '<div class="flex-1 h-2.5 bg-slate-100 rounded-full overflow-hidden">' +
          '<div class="h-full bg-violet-400 rounded-full transition-all duration-700" style="width:' +
          percentage +
          '%"></div>' +
          "</div>" +
          '<span class="text-[11px] font-semibold text-slate-500 w-6 text-right">' +
          keyword.count +
          "</span>";
        keywordContainer.appendChild(row);
      });
    }
  }
})();
