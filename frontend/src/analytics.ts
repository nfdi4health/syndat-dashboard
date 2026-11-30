type Gtag = (...args: unknown[]) => void;

declare global {
  interface Window {
    dataLayer?: unknown[];
    gtag?: Gtag;
  }
}

/**
 * Google Analytics measurement id, injected at build time via
 * `VITE_GA_MEASUREMENT_ID`. It is empty by default so that local builds,
 * `docker compose` and self-hosted deployments ship without analytics.
 * Only the public instance and the published release artifacts set it.
 */
export const GA_MEASUREMENT_ID = (import.meta.env.VITE_GA_MEASUREMENT_ID ?? "").trim();

/**
 * Loads gtag.js and configures the page view for the given measurement id.
 * Returns `false` and does nothing when no id is configured.
 */
export function initAnalytics(measurementId: string = GA_MEASUREMENT_ID): boolean {
  const id = measurementId.trim();

  if (!id) {
    return false;
  }

  if (document.querySelector(`script[data-ga-measurement-id="${id}"]`)) {
    return true;
  }

  const script = document.createElement("script");
  script.async = true;
  script.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(id)}`;
  script.dataset.gaMeasurementId = id;
  document.head.appendChild(script);

  const gtag: Gtag = (...args) => {
    window.dataLayer = window.dataLayer ?? [];
    window.dataLayer.push(args);
  };

  window.gtag = gtag;
  gtag("js", new Date());
  gtag("config", id);

  return true;
}
