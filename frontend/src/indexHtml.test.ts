import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, test } from "vitest";

const indexHtmlPath = resolve(process.cwd(), "index.html");

describe("index.html", () => {
  const html = readFileSync(indexHtmlPath, "utf8");

  // Analytics is opt-in at build time (VITE_GA_MEASUREMENT_ID) so that local
  // builds, docker compose and self-hosted instances ship without gtag.
  test("does not hardcode Google Analytics", () => {
    expect(html).not.toContain("googletagmanager.com");
    expect(html).not.toContain("gtag(");
  });
});
