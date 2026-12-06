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

  const trendMeaning = (trend) => {
    if (!trend || typeof trend.significant !== "boolean") {
      return "The trend test could not be calculated.";
    }
    if (trend.significant) {
      const correlationNote =
        typeof trend.autocorrelation_lag1 === "number" &&
        Math.abs(trend.autocorrelation_lag1) >= 0.3
          ? " Consecutive years are correlated, which may make the test overstate certainty."
          : "";
      return `Under the test assumptions, a pattern this consistent would be unlikely if there were no monotonic trend.${correlationNote}`;
    }
    return "The test does not find strong enough evidence of a monotonic pattern; that is not proof that no change occurred.";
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
      `${formatTrend(temperature)}. ${trendMeaning(temperature)} This is a result for the one supplied ERA5 location, not Hungary.`;
    document.getElementById("hot-finding").textContent =
      `${formatTrend(hot)}. ${trendMeaning(hot)}`;
    document.getElementById("rain-finding").textContent =
      `${formatTrend(rain)}. ${trendMeaning(rain)}`;
    document.getElementById("cdd-finding").textContent =
      `${formatTrend(cdd)}. ${trendMeaning(cdd)} CDD is a dry-spell proxy, not a comprehensive drought measure.`;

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
    const chapters = [...document.querySelectorAll(".sticky-chapter")];
    if (!chapters.length) return;

    const chartDescriptions = {
      temperature_annual: "Annual mean temperature with five-year moving mean",
      temperature_anomaly: "Annual temperature anomalies relative to the 1961-1990 mean",
      hot_days: "Annual hot-day counts",
      heatwaves: "Five annual heatwave metrics",
    };
    let updateScheduled = false;

    const updateActiveSteps = () => {
      updateScheduled = false;
      const centerY = window.innerHeight / 2;

      chapters.forEach((chapter) => {
        const chapterRect = chapter.getBoundingClientRect();
        if (chapterRect.top > centerY || chapterRect.bottom < centerY) return;

        const steps = [...chapter.querySelectorAll(".step")];
        const centeredStep = steps.reduce((closest, step) => {
          const rect = step.getBoundingClientRect();
          const distance = Math.abs((rect.top + rect.bottom) / 2 - centerY);
          if (!closest || distance < closest.distance) return { step, distance };
          return closest;
        }, null)?.step;
        if (!centeredStep) return;

        steps.forEach((step) => {
          step.classList.toggle("is-active", step === centeredStep);
        });

        const image = chapter.querySelector(".sticky-figure img");
        const chart = centeredStep.dataset.chart;
        if (image && chart) {
          const source = `assets/charts/${chart}.svg`;
          if (!image.getAttribute("src").endsWith(source)) {
            image.src = source;
            image.alt = chartDescriptions[chart] || "Climate chart";
          }
        }
      });
    };

    const scheduleUpdate = () => {
      if (updateScheduled) return;
      updateScheduled = true;
      window.requestAnimationFrame(updateActiveSteps);
    };

    window.addEventListener("scroll", scheduleUpdate, { passive: true });
    window.addEventListener("resize", scheduleUpdate);
    scheduleUpdate();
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
