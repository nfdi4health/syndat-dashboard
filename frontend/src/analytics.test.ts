import { afterEach, describe, expect, test } from "vitest";
import { initAnalytics } from "./analytics";

const reset = () => {
  document.head.innerHTML = "";
  delete window.dataLayer;
  delete window.gtag;
};

describe("initAnalytics", () => {
  afterEach(reset);

  test("does nothing when no measurement id is configured", () => {
    expect(initAnalytics()).toBe(false);
    expect(document.head.querySelector("script[src*='googletagmanager.com']")).toBeNull();
  });

  test("does nothing for a blank measurement id", () => {
    expect(initAnalytics("   ")).toBe(false);
    expect(document.head.querySelector("script[src*='googletagmanager.com']")).toBeNull();
  });

  test("loads gtag.js and configures the measurement id", () => {
    expect(initAnalytics("G-TEST123")).toBe(true);

    const script = document.head.querySelector<HTMLScriptElement>(
      "script[data-ga-measurement-id='G-TEST123']",
    );
    expect(script).not.toBeNull();
    expect(script?.async).toBe(true);
    expect(script?.src).toBe("https://www.googletagmanager.com/gtag/js?id=G-TEST123");

    expect(window.dataLayer).toEqual([["js", expect.any(Date)], ["config", "G-TEST123"]]);
    expect(typeof window.gtag).toBe("function");
  });

  test("is idempotent", () => {
    initAnalytics("G-TEST123");
    const scriptCount = document.head.querySelectorAll("script").length;

    expect(initAnalytics("G-TEST123")).toBe(true);
    expect(document.head.querySelectorAll("script").length).toBe(scriptCount);
    expect(window.dataLayer).toHaveLength(2);
  });
});
