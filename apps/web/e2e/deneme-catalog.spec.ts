import { readFileSync } from "node:fs";
import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

test.use({ serviceWorkers: "block", trace: "off" });

test("multi-deneme catalog lets student choose category and deneme pack accessibly", async ({ page }) => {
  const catalogPath = process.env.E2E_PRIVATE_DENEME_CATALOG;
  test.skip(!catalogPath, "Run with E2E_PRIVATE_DENEME_CATALOG to test the full multi-deneme catalog.");

  const catalog = JSON.parse(readFileSync(catalogPath!, "utf8")) as {
    categories: { id: string; title: string }[];
    packs: { pack_id: string; category_id: string; title: string; question_count: number }[];
  };
  expect(catalog.categories.length).toBe(4);
  expect(catalog.packs.length).toBeGreaterThan(50);

  await page.goto("/?mode=student&view=exam");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("AYT Tarih denemesi");
  await expect(page.locator("#exam-category")).toBeVisible();
  await expect(page.locator("#exam-pack")).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);

  // Switch to AYT Tarih Tarama Testleri and select Tarama Testi 1
  await page.locator("#exam-category").selectOption("tarama_testleri");
  const tarama1 = catalog.packs.find(item => item.pack_id === "tarama-01")!;
  await expect(page.locator("#exam-pack")).toHaveValue("tarama-01");

  let started: Record<string, unknown> | undefined;
  page.on("response", async response => {
    if (response.ok() && response.request().method() === "POST" && /\/student\/exams\/sessions$/.test(response.url())) {
      started = await response.json() as Record<string, unknown>;
    }
  });

  await page.getByRole("button", { name: "Provayı başlat", exact: true }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(`${tarama1.title} · Soru 1 / ${tarama1.question_count}`);
  await expect.poll(() => started).toBeTruthy();
  expect(JSON.stringify((started as { questions: unknown[] }).questions)).not.toMatch(/correct_answer|correct_label|explanation/);
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);

  // Answer first question, finish, verify summary, and clean up
  await page.locator('input[name="exam-answer"]').first().check();
  await expect(page.getByText("Yanıt kaydedildi.")).toBeVisible();
  page.once("dialog", dialog => dialog.accept());
  await page.getByRole("button", { name: "Provayı bitir", exact: true }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Deneme sonuçları");
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);

  page.once("dialog", dialog => dialog.accept());
  await page.getByRole("button", { name: "Prova verisini sil", exact: true }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("AYT Tarih denemesi");
});
