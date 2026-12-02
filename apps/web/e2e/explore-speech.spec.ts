import { expect, test } from "@playwright/test";

test("spoken exploration announces the selected card when enabled", async ({ page }) => {
  const spoken: string[] = [];
  await page.route("**/api/v1/student/interface-speech", async route => {
    spoken.push((route.request().postDataJSON() as { text: string }).text);
    await route.fulfill({ status: 503, contentType: "application/json", body: "{}" });
  });
  await page.goto("/");
  await page.getByRole("button", { name: "Sesli keşfi başlat" }).click();
  await page.getByRole("button", { name: "Sonraki alan" }).click();
  await expect.poll(() => spoken.some(value => value.includes("Öğretmen alanına geç"))).toBe(true);
  await page.getByRole("button", { name: "Keşif sesini kapat" }).click();
  await expect(page.getByRole("button", { name: "Keşif sesini aç" })).toBeVisible();
});

test("a touch activation uses the native link without an extra app-level double tap", async ({ browser }) => {
  const context = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, serviceWorkers: "block" });
  const page = await context.newPage();
  await page.goto("/");
  await page.getByRole("link", { name: /Öğrenci olarak devam et/ }).tap();
  await expect(page).toHaveURL(/mode=student/);
  await expect(page.getByRole("heading", { name: "Dokuzuncu sınıf tarih kitabı" })).toBeVisible();
  await context.close();
});

function silentWav(durationSeconds = 0.8, sampleRate = 8000): Buffer {
  const dataBytes = Math.floor(durationSeconds * sampleRate) * 2;
  const header = Buffer.alloc(44 + dataBytes);
  header.write("RIFF", 0);
  header.writeUInt32LE(36 + dataBytes, 4);
  header.write("WAVE", 8);
  header.write("fmt ", 12);
  header.writeUInt32LE(16, 16);
  header.writeUInt16LE(1, 20);
  header.writeUInt16LE(1, 22);
  header.writeUInt32LE(sampleRate, 24);
  header.writeUInt32LE(sampleRate * 2, 28);
  header.writeUInt16LE(2, 32);
  header.writeUInt16LE(16, 34);
  header.write("data", 36);
  header.writeUInt32LE(dataBytes, 40);
  return header;
}

test.describe("hover speech isolation", () => {
  test.use({ serviceWorkers: "block" });

  test("hovering buttons does not collide with active question or choice reading", async ({ page }) => {
    const interfaceSpoken: string[] = [];
    const wav = silentWav(1.0);
    await page.route("**/api/v1/student/interface-speech", async route => {
      interfaceSpoken.push((route.request().postDataJSON() as { text: string }).text);
      await route.fulfill({ status: 200, contentType: "audio/wav", body: wav });
    });
    await page.route(/\/api\/v1\/student\/exams\/sessions\/[^/]+\/questions\/[^/]+\/audio\/[^/]+/, async route => {
      await route.fulfill({
        status: 200,
        contentType: "audio/wav",
        headers: { "X-Audio-Source": "fine-tuned-v5" },
        body: wav,
      });
    });

    await page.goto("/?mode=student&view=exam");
    await page.getByRole("button", { name: "Provayı başlat", exact: true }).click();
    const readQuestionButton = page.getByRole("button", { name: "▶ Soruyu oku" });
    await expect(readQuestionButton).toBeVisible();

    // Idle hover speaks interface buttons normally once unlocked.
    await page.getByRole("button", { name: "Provayı bitir" }).hover();
    await expect.poll(() => interfaceSpoken.some(text => text.includes("Provayı bitir"))).toBe(true);

    const countBeforeReading = interfaceSpoken.length;
    await readQuestionButton.click();
    await expect(page.getByRole("button", { name: "■ Durdur" })).toBeVisible();

    // Moving the mouse across navigation/choice buttons while question audio plays must stay quiet.
    await page.getByRole("button", { name: "☰ Şıkları oku" }).hover();
    await page.waitForTimeout(300);
    await page.getByRole("button", { name: "Sonraki →" }).hover();
    await page.waitForTimeout(300);
    expect(interfaceSpoken.slice(countBeforeReading)).toEqual([]);

    // After stopping question playback, hovering a previously skipped button announces it cleanly.
    await page.getByRole("button", { name: "■ Durdur" }).click();
    await page.getByRole("button", { name: "☰ Şıkları oku" }).hover();
    await expect.poll(() => interfaceSpoken.slice(countBeforeReading).some(text => text.includes("Şıkları oku"))).toBe(true);
  });

  test("companion assistant supports warm greetings, wake-word hands-free trigger, and post-exam coaching", async ({ page }) => {
    const interfaceSpoken: string[] = [];
    const wav = silentWav(0.3);
    await page.route("**/api/v1/student/interface-speech", async route => {
      interfaceSpoken.push((route.request().postDataJSON() as { text: string }).text);
      await route.fulfill({ status: 200, contentType: "audio/wav", body: wav });
    });

    await page.addInitScript(() => {
      const state = window as Window & {
        emitWakeSpeech?: (transcript: string, isFinal?: boolean) => void;
      };
      class MockSpeechRecognition {
        lang = "";
        continuous = false;
        interimResults = false;
        maxAlternatives = 1;
        onstart: (() => void) | null = null;
        onend: (() => void) | null = null;
        onresult: ((event: { results: { isFinal: boolean; [index: number]: { transcript: string } }[] }) => void) | null = null;
        onerror: ((event: { error: string }) => void) | null = null;
        start() {
          if (this.continuous) {
            state.emitWakeSpeech = (transcript: string, isFinal = true) => {
              this.onresult?.({ results: [{ isFinal, 0: { transcript } }] });
            };
          }
          this.onstart?.();
        }
        abort() { this.onend?.(); }
      }
      Object.defineProperty(window, "SpeechRecognition", { configurable: true, value: MockSpeechRecognition });
    });

    await page.goto("/?mode=student&view=exam");
    await page.getByRole("button", { name: "Komut yaz ve neredeyim seçeneklerini aç" }).click();
    await page.getByLabel("İşlemi yazarak da iletebilirsin").fill("merhaba");
    await page.getByRole("button", { name: "Uygula" }).click();
    await expect.poll(() => interfaceSpoken.some(t => t.includes("Merhaba, ben Eriş"))).toBe(true);

    // Enable browser wake word ("Uyandır"); once confirmation finishes speaking, wake listener arms and runs "Hey Eriş başlat"
    await page.getByRole("button", { name: /Sürekli uyandırma kapalı/ }).click();
    await expect.poll(() => page.evaluate(() => Boolean((window as Window & { emitWakeSpeech?: unknown }).emitWakeSpeech))).toBe(true);
    await page.evaluate(() => {
      (window as Window & { emitWakeSpeech?: (t: string) => void }).emitWakeSpeech?.("Hey Eriş başlat");
    });
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(/Soru 1 \/ /);

    // In active exam, "koçla çözelim" gives helpful guidance instead of "eşleştiremedim" error
    await page.getByLabel("İşlemi yazarak da iletebilirsin").fill("koçla çözelim");
    await page.getByRole("button", { name: "Uygula" }).click();
    await expect.poll(() => interfaceSpoken.some(t => t.includes("kilitli"))).toBe(true);
    expect(interfaceSpoken.some(t => t.includes("eşleştiremedim"))).toBe(false);
  });
});
