import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";
import {
  E2E_API_URL,
  demoData,
  expectUploadSuccess,
  uploadFile,
} from "./helpers";

/** Column names of a CSV, without the identifier column the API drops. */
function dataColumns(file: string): string[] {
  const header = readFileSync(file, "utf8").split("\n")[0].trim();
  return header.split(",").filter((name) => name !== "SUBJID");
}

test.describe("post-processing options", () => {
  test("normalize scale accepts demo data that mixes text and numbers", async ({
    page,
    request,
  }) => {
    // The demo data is the report from #183: its text columns made syndat's
    // normalize_scale raise, so the upload form reported a server error.
    await page.goto("/input");

    await uploadFile(page, "Real Data", demoData("heart-disease-real.csv"));
    await expectUploadSuccess(page, "Real Data");

    const syntheticCard = page.locator(".uploadSubCard", {
      has: page.getByRole("heading", { name: "Synthetic Data" }),
    });
    await syntheticCard
      .locator('input[type="file"]')
      .setInputFiles(demoData("heart-disease-synthetic.csv"));
    // Post-processing runs when the synthetic file is uploaded, so the option
    // has to be ticked before that.
    await syntheticCard.getByRole("checkbox").first().check();
    await syntheticCard.getByRole("button", { name: "Upload", exact: true }).click();

    await expect(
      syntheticCard.getByText(/Post-processing applied to synthetic data/)
    ).toBeVisible();

    // The rewrite must hand back the uploaded columns, text ones included.
    const response = await request.get(
      `${E2E_API_URL}/datasets/default/patients/synthetic`
    );
    expect(response.ok()).toBeTruthy();
    const columns = await response.json();
    expect(columns.map((column: { name: string }) => column.name)).toEqual(
      dataColumns(demoData("heart-disease-synthetic.csv"))
    );
    const sex = columns.find((column: { name: string }) => column.name === "sex");
    expect(sex.options).toEqual(expect.arrayContaining(["female", "male"]));
  });
});
