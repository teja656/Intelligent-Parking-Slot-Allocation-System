// 🌈 SmartMallAI Dashboard Script
// Handles chart animation, smooth transitions, and minor UI effects.

// --- Chart Animation Utility ---
function animateChart(chart, targetData, duration = 1000) {
  const startData = chart.data.datasets[0].data.map(() => 0);
  const startTime = performance.now();

  function update(timestamp) {
    const progress = Math.min((timestamp - startTime) / duration, 1);
    const newData = targetData.map((val, i) => val * progress);
    chart.data.datasets[0].data = newData;
    chart.update();

    if (progress < 1) requestAnimationFrame(update);
  }

  requestAnimationFrame(update);
}

// --- Glow Effect for Cards ---
document.querySelectorAll(".result-card").forEach((card) => {
  card.addEventListener("mouseenter", () => {
    card.style.boxShadow = "0 0 25px rgba(0, 194, 255, 0.6)";
  });
  card.addEventListener("mouseleave", () => {
    card.style.boxShadow = "0 0 15px rgba(0, 194, 255, 0.2)";
  });
});

// --- Toast Notification ---
function showToast(message, type = "info") {
  const toast = document.createElement("div");
  toast.className = `position-fixed top-0 end-0 m-3 p-3 rounded text-white bg-${type}`;
  toast.style.zIndex = 1055;
  toast.innerHTML = `<strong>${type.toUpperCase()}:</strong> ${message}`;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
}

// --- Emotion Chart Initialization (if exists) ---
document.addEventListener("DOMContentLoaded", () => {
  const emotionChart = document.getElementById("emotionChart");
  if (emotionChart) {
    const ctx = emotionChart.getContext("2d");
    const labels = Object.keys(window.emotionCounts || {});
    const data = Object.values(window.emotionCounts || {});

    const chart = new Chart(ctx, {
      type: "bar",
      data: {
        labels: labels,
        datasets: [
          {
            label: "Emotions",
            data: data,
            backgroundColor: "rgba(0, 194, 255, 0.6)",
            borderColor: "rgba(0, 194, 255, 1)",
            borderWidth: 1,
          },
        ],
      },
      options: {
        responsive: true,
        scales: {
          y: {
            beginAtZero: true,
            ticks: { color: "#fff" },
          },
          x: {
            ticks: { color: "#fff" },
          },
        },
        plugins: {
          legend: { labels: { color: "#fff" } },
        },
      },
    });

    animateChart(chart, data, 1200);
  }

  // Add greeting toast when page loads
  showToast("Welcome to SmartMallAI Dashboard 🧠", "info");
});
