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

  const setStickyFigureVisibility = (image, visible) => {
    if (!visible) {
      image.dataset.stickyVisible = "false";
      image.style.opacity = "0";
      image.style.visibility = "hidden";
      return;
    }

    image.style.visibility = "visible";
    if (image.dataset.stickyVisible === "true") {
      image.style.opacity = "1";
      return;
    }

    image.dataset.stickyVisible = "true";
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      image.style.opacity = "1";
      return;
    }

    image.style.opacity = "0";
    const fadeIn = () => {
      window.requestAnimationFrame(() => {
        if (image.dataset.stickyVisible === "true") {
          image.style.opacity = "1";
        }
      });
    };

    if (image.complete && image.naturalWidth > 0) {
      fadeIn();
    } else {
      image.addEventListener("load", fadeIn, { once: true });
    }
  };

  const conciseTrend = (indicator) => {
    const trend = trendResults.find((row) => row.indicator === indicator);
    if (!trend || typeof trend.slope_per_decade !== "number") {
      return "Trend estimate unavailable.";
    }

    const unit = {
      degrees_c: "°C",
      days: "days",
      events: "events",
      mm: "mm",
    }[trend.unit] || trend.unit;
    const slope = `${trend.slope_per_decade >= 0 ? "+" : ""}${number(trend.slope_per_decade)} ${unit} per decade`;
    const evidence = trend.significant
      ? "The test finds evidence of a monotonic trend."
      : "The test finds no clear evidence of a monotonic trend.";
    return `Trend: ${trend.direction} (${slope}). ${evidence}`;
  };

  let figureManifest = [];
  let trendResults = [];
  let scheduleStickyUpdate = () => {};

  function fillData(data) {
    figureManifest = data.figure_manifest;
    trendResults = data.trend_summary.results;
    const temperature = findTrend(data, "annual_mean_temperature");
    const hot = findTrend(data, "hot_days");
    const rain = findTrend(data, "annual_precipitation");
    const cdd = findTrend(data, "consecutive_dry_days");
    const nationalReady = data.metadata.national_stage_ready === true;
    const sampleCount = data.metadata.sample_location_count;
    const sampleNote = nationalReady
      ? `Sparse-sample estimate across ${sampleCount} locations; not official national observations or an exact area-weighted average.`
      : "Local-only development result; not a national estimate.";

    document.getElementById("headline-temperature").textContent =
      `${number(temperature.slope_per_decade)} °C`;
    document.getElementById("headline-hot").textContent =
      `${number(hot.slope_per_decade)} days`;
    document.getElementById("headline-rain").textContent =
      `${number(rain.slope_per_decade)} mm`;

    document.getElementById("temperature-finding").textContent =
      `${formatTrend(temperature)}. ${trendMeaning(temperature)} ` +
      (nationalReady
        ? `This is a sparse-sample estimate from ${sampleCount} ERA5 locations, not an official national observation or exact area-weighted average.`
        : "This is a local-only result, not a national estimate.");
    document.getElementById("hot-finding").textContent =
      `${formatTrend(hot)}. ${trendMeaning(hot)} ${sampleNote}`;
    document.getElementById("cdd-finding").textContent =
      `${formatTrend(cdd)}. ${trendMeaning(cdd)} ${sampleNote} CDD is a dry-spell proxy, not a comprehensive drought measure.`;
    document.querySelectorAll("[data-trend-indicator]").forEach((element) => {
      element.textContent = conciseTrend(element.dataset.trendIndicator);
    });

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
      nationalReady
        ? `Computed values loaded for a validated ${sampleCount}-location ERA5 sample estimate.`
        : "Computed values loaded from the static local-only results file.";
    document.getElementById("story-scope").textContent = nationalReady
      ? `A 1956-2025 ERA5 estimate from ${sampleCount} geographically distributed locations on an approximately 1° Hungary sample lattice. It is not an official observation series or exact area-weighted national average.`
      : "A local-only ERA5 development story. The available results are not national findings.";
    document.getElementById("temperature-chapter-title").textContent =
      nationalReady ? "Warming Across the Sample" : "A Warming Local Series";
    document.getElementById("coverage-description").textContent = nationalReady
      ? `${sampleCount} complete ERA5 sample locations on the validated in-country 1° lattice for 1956-2025. The sample is sparse and is not an official national station network.`
      : "Only a local development series is currently available; it is not a national sample.";
    document.getElementById("aggregation-description").textContent = nationalReady
      ? "Nonlinear indicators are calculated at each location first, then combined with normalized cosine-latitude weights. This approximates spatial coverage; it is not an exact area-weighted national average."
      : "The national estimate uses normalized cosine-latitude weights only after a distributed, boundary-validated sample is ready.";
    document.getElementById("boundary-attribution").textContent =
      `File: ${data.metadata.boundary?.file || "Hungary boundary"}. ` +
      `Source: ${data.metadata.boundary_source || "unknown"}. ` +
      `License: ${data.metadata.boundary_license || "unknown"}.`;
    document.getElementById("temperature-sticky").alt = nationalReady
      ? "Annual mean temperature estimate from sampled ERA5 locations with a five-year moving mean"
      : "Annual mean temperature at the local development location with a five-year moving mean";
    document.getElementById("heat-sticky").alt = nationalReady
      ? "Annual hot-day count estimate from sampled ERA5 locations"
      : "Annual hot-day count at the local development location";
    const projectionHorizon = data.model_evaluation.horizon[1];
    document.getElementById("extrapolation-chart").alt = nationalReady
      ? `Sampled annual mean temperature and conditional linear extrapolation through ${projectionHorizon}`
      : `Local annual mean temperature and conditional linear extrapolation through ${projectionHorizon}`;

    const mapSteps = document.querySelectorAll("#map-steps .step");
    const mapKeys = [...mapSteps].map((step) => step.dataset.chart);
    const maps = new Map(
      data.figure_manifest
        .filter((figure) => mapKeys.includes(figure.key))
        .map((figure) => [figure.key, figure]),
    );
    const mapFallback = document.getElementById("map-unavailable");
    const mapStepContainer = document.getElementById("map-steps");
    const mapFigure = document.getElementById("map-figure");
    const mapMethod = document.getElementById("map-method");
    if (nationalReady && mapKeys.every((key) => maps.has(key))) {
      mapSteps.forEach((step) => {
        const map = maps.get(step.dataset.chart);
        step.querySelector(".map-finding").textContent = map.description;
      });
      mapFallback.hidden = true;
      mapStepContainer.hidden = false;
      mapFigure.hidden = false;
      mapMethod.hidden = false;
    } else {
      mapFallback.hidden = false;
      mapStepContainer.hidden = true;
      mapFigure.hidden = true;
      mapMethod.hidden = true;
      document.getElementById("map-warning").textContent = nationalReady
        ? "The national sample passed readiness checks, but all four map assets are not registered in the public results."
        : "The supplied boundary and sample have not yet passed validation. No map, interpolation, or filled national heatmap is shown.";
    }

    scheduleStickyUpdate();
  }

  function setupStickyFigures() {
    const chapters = [...document.querySelectorAll(".sticky-chapter")];
    if (!chapters.length) return;

    let updateScheduled = false;

    const updateActiveSteps = () => {
      updateScheduled = false;
      const centerY = window.innerHeight / 2;
      const compactLayout = window.matchMedia("(max-width: 850px)").matches;

      chapters.forEach((chapter) => {
        const chapterRect = chapter.getBoundingClientRect();
        const steps = [...chapter.querySelectorAll(".step")];
        const image = chapter.querySelector(".sticky-figure img");
        if (chapterRect.top <= centerY && chapterRect.bottom >= centerY) {
          const centeredStep = steps.reduce((closest, step) => {
            const rect = step.getBoundingClientRect();
            const distance = Math.abs((rect.top + rect.bottom) / 2 - centerY);
            if (!closest || distance < closest.distance) return { step, distance };
            return closest;
          }, null)?.step;

          if (centeredStep) {
            steps.forEach((step) => {
              step.classList.toggle("is-active", step === centeredStep);
            });

            const chart = centeredStep.dataset.chart;
            const figure = figureManifest.find((entry) => entry.key === chart);
            if (image && figure && image.dataset.figureKey !== chart) {
              image.src = figure.path;
              image.alt = `${figure.title}. ${figure.description}`;
              image.dataset.figureKey = chart;
            }
          }
        }

        if (image) {
          if (compactLayout) {
            image.style.removeProperty("visibility");
            image.style.removeProperty("opacity");
            image.style.removeProperty("--sticky-image-offset-y");
            delete image.dataset.stickyOffsetY;
            image.dataset.stickyVisible = "true";
          } else {
            const heading = chapter.querySelector(".chapter-steps > header");
            if (!heading) return;

            const previousOffset = Number(image.dataset.stickyOffsetY || 0);
            const imageRect = image.getBoundingClientRect();
            const baseTop = imageRect.top - previousOffset;
            const baseBottom = imageRect.bottom - previousOffset;
            const headingBottom = heading.getBoundingClientRect().bottom;
            const sectionTop = chapterRect.top;
            const minimumTop = Math.max(headingBottom + 24, sectionTop + 24);
            const neededOffset = Math.max(0, minimumTop - baseTop);
            const availableOffset = Math.max(0, window.innerHeight - 24 - baseBottom);
            const offset = Math.min(neededOffset, availableOffset);

            setStickyFigureVisibility(
              image,
              neededOffset <= availableOffset + 0.5,
            );
            if (Math.abs(offset - previousOffset) > 0.5) {
              image.style.setProperty("--sticky-image-offset-y", `${offset}px`);
              image.dataset.stickyOffsetY = `${offset}`;
            }
          }
        }
      });
    };

    scheduleStickyUpdate = () => {
      if (updateScheduled) return;
      updateScheduled = true;
      window.requestAnimationFrame(updateActiveSteps);
    };

    chapters.forEach((chapter) => {
      chapter.querySelector(".sticky-figure img")?.addEventListener(
        "load",
        scheduleStickyUpdate,
      );
    });
    window.addEventListener("scroll", scheduleStickyUpdate, { passive: true });
    window.addEventListener("resize", scheduleStickyUpdate);
    scheduleStickyUpdate();
  }

  fetch("assets/data/results.json")
    .then((response) => {
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response.json();
    })
    .then(fillData)
    .catch(() => {
      document.getElementById("headline-error").textContent =
        "Could not load static results.json. The static text and figures remain available as fallbacks.";
    });

  setupStickyFigures();
})();
