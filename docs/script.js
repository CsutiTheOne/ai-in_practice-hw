(() => {
  "strict";

  const number = (value, digits = 2) =>
    typeof value === "number" ? value.toFixed(digits) : "--";

  const findTrend = (data, indicator) =>
    data.trend_summary.results.find((row) => row.indicator === indicator);

  const formatTrend = (trend, digits = 2) => {
    if (!trend || typeof trend.slope_per_decade !== "number") return "Trend unavailable";
    return `${trend.direction} · ${trend.slope_per_decade >= 0 ? "+" : ""}${number(trend.slope_per_decade, digits)} ${trend.unit.replace("_", " ")} per decade`;
  };

  function fillData(data) {
    const temperature = findTrend(data, "annual_mean_temperature");
    const hot = findTrend(data, "hot_days");
    const rain = findTrend(data, "annual_precipitation");
    const cdd = findTrend(data, "consecutive_dry_days");

    document.getElementById("headline-temperature").textContent =
      `${number(temperature.slope_per_decade)} °C`;
    document.getElementById("headline-hot").textContent =
      `${number(hot.slope_per_decade)} days`;
    document.getElementById("headline-rain").textContent =
      `${number(rain.slope_per_decade)} mm`;

    document.getElementById("temperature-finding").textContent =
      `${formatTrend(temperature)}; p=${number(temperature.p_value, 6)}. This is a result for the one supplied ERA5 location, not Hungary.`;
    document.getElementById("hot-finding").textContent =
      `${formatTrend(hot)}; p=${number(hot.p_value, 6)}.`;
    document.getElementById("rain-finding").textContent =
      `${formatTrend(rain)}; p=${number(rain.p_value, 3)}. The precipitation trend is not statistically significant at alpha=0.05.`;
    document.getElementById("cdd-finding").textContent =
      `${formatTrend(cdd)}; p=${number(cdd.p_value, 3)}. CDD is a dry-spell proxy, not a comprehensive drought measure.`;

    const acceleration = data.trend_summary.warming_acceleration;
    document.getElementById("acceleration-finding").textContent =
      `1956-1979: ${number(acceleration.before_slope_per_decade)} °C/decade; ` +
      `1980-2025: ${number(acceleration.after_slope_per_decade)} °C/decade. ` +
      acceleration.claim;

    const evaluation = data.model_evaluation.evaluation;
    const modelGrid = document.getElementById("model-findings");
    modelGrid.innerHTML = `
      <div><strong>OLS holdout MAE</strong><br>${number(evaluation.model_mae_c)} °C</div>
      <div><strong>OLS holdout RMSE</strong><br>${number(evaluation.model_rmse_c)} °C</div>
      <div><strong>Training-mean baseline MAE</strong><br>${number(evaluation.baseline_mae_c)} °C</div>
      <div><strong>Training-mean baseline RMSE</strong><br>${number(evaluation.baseline_rmse_c)} °C</div>
    `;
    document.getElementById("headline-error").textContent =
      "Computed values loaded from the static local-only results file.";
  }

  function setupStickyFigures() {
    if (!("IntersectionObserver" in window) || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      return;
    }
    const observers = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-active");
        const chart = entry.target.dataset.chart;
        const sticky = entry.target.closest(".sticky-chapter").querySelector(".sticky-figure img");
        if (chart) sticky.src = `assets/charts/${chart}.svg`;
        entry.target.closest(".sticky-chapter")
          .querySelectorAll(".step")
          .forEach((step) => {
            if (step !== entry.target) step.classList.remove("is-active");
          });
      });
    }, { threshold: 0.55 });
    document.querySelectorAll(".step").forEach((step) => observers.observe(step));
  }

  fetch("assets/data/results.json")
    .then((response) => {
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response.json();
    })
    .then(fillData)
    .catch(() => {
      document.getElementById("headline-error").textContent =
        "Could not load static results.json. The figures remain accessible as fallbacks.";
    });

  setupStickyFigures();
})();
