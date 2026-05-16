(function () {
  var dataEl = document.getElementById("overview-data");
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
  var monthlyData = parseJson("monthlyData", []);
  var positiveCount = parseInt(dataEl.dataset.positiveCount || "0", 10);
  var neutralCount = parseInt(dataEl.dataset.neutralCount || "0", 10);
  var negativeCount = parseInt(dataEl.dataset.negativeCount || "0", 10);
  var averageRating = dataEl.dataset.avgRating || "0";
  var hasData = positiveCount + neutralCount + negativeCount > 0;

  Chart.defaults.font.family = "'Inter', 'system-ui', 'sans-serif'";
  Chart.defaults.color = "#64748b";

  var barCanvas = document.getElementById("reviewsBarChart");
  if (barCanvas) {
    new Chart(barCanvas.getContext("2d"), {
      type: "bar",
      data: {
        labels: monthLabels,
        datasets: [
          {
            label: "Reviews",
            data: monthlyData,
            backgroundColor: "rgba(52, 84, 209, 0.8)",
            hoverBackgroundColor: "rgba(52, 84, 209, 1)",
            borderRadius: 8,
            borderSkipped: false,
            barThickness: 32,
            maxBarThickness: 40,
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
            ticks: { font: { size: 12, weight: "500" } },
          },
          y: {
            beginAtZero: true,
            grid: { color: "#f1f5f9" },
            border: { display: false },
            ticks: { stepSize: 1, font: { size: 12 }, padding: 8 },
          },
        },
      },
    });
  }

  var donutCanvas = document.getElementById("sentimentDonut");
  if (donutCanvas) {
    new Chart(donutCanvas.getContext("2d"), {
      type: "doughnut",
      data: {
        labels: ["Positive (4-5★)", "Neutral (3★)", "Negative (1-2★)"],
        datasets: [
          {
            data: hasData ? [positiveCount, neutralCount, negativeCount] : [1],
            backgroundColor: hasData
              ? ["rgba(52,84,209,0.85)", "rgba(251,191,36,0.85)", "rgba(251,113,133,0.85)"]
              : ["#f1f5f9"],
            hoverBackgroundColor: hasData
              ? ["rgba(52,84,209,1)", "rgba(251,191,36,1)", "rgba(251,113,133,1)"]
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
            enabled: hasData,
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
            ctx.font = "bold 28px Satoshi, Inter, sans-serif";
            ctx.fillStyle = "#1a1a2e";
            ctx.fillText(hasData ? averageRating : "—", width / 2, height / 2 - 6);
            ctx.font = "500 11px Inter, sans-serif";
            ctx.fillStyle = "#94a3b8";
            ctx.fillText(hasData ? "avg rating" : "no data", width / 2, height / 2 + 16);
            ctx.restore();
          },
        },
      ],
    });
  }
})();
