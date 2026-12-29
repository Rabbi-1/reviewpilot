import { expect, test } from "@playwright/test";

test("the illustration points to a single underline", async ({ page }) => {
  await page.goto("/");
  const input = page.getByRole("textbox");
  const art = page.locator('img[src="/pointing.png"]');
  await art.evaluate((image: HTMLImageElement) => image.decode());
  await page.evaluate(() => document.fonts.ready);
  await expect(art).toBeVisible();
  await expect(input).toHaveCSS("border-bottom-width", "1px");
  await expect(input).toHaveCSS("border-top-width", "0px");
  const field = await input.boundingBox();
  const image = await art.boundingBox();
  if (!field || !image) throw new Error("Missing field or illustration");

  const tipX = image.x + image.width * (491 / 1152);
  const tipY = image.y + image.height * (830 / 2048);
  const gap = tipY - (field.y + field.height);
  expect(Math.abs(tipX - (field.x + field.width / 2))).toBeLessThan(1);
  expect(gap).toBeGreaterThan(0);
  expect(gap).toBeLessThan(16);

  await input.focus();
  await expect(input).toHaveCSS("border-bottom-width", "3px");
  await expect(input).toHaveCSS("outline-style", "none");
  expect(await input.boundingBox()).toEqual(field);
});

test("the offline demo leaves the visitor's PR URL untouched", async ({
  page,
  context,
  baseURL,
  viewport,
  hasTouch,
}) => {
  const home = new URL("/", baseURL);
  const blocked: string[] = [];
  await context.route("**/*", (route) => {
    const request = route.request();
    const url = new URL(request.url());
    if (
      url.origin !== home.origin ||
      url.pathname.startsWith("/api/") ||
      url.href.includes("never-submit") ||
      request.postData()?.includes("never-submit")
    ) {
      blocked.push(request.url());
      return route.abort();
    }
    return route.continue();
  });

  await page.goto("/");
  const input = page.getByRole("textbox", {
    name: /public github pull request url/i,
  });
  const demo = page.getByRole("button", { name: /try a demo/i });
  const review = page.getByRole("article", { name: /mock review.*PR #42/i });
  const pr = "https://github.com/octocat/never-submit-this-pull-request/pull/1234";
  await input.fill(pr);
  await expect(page.getByRole("button", { name: /analyze PR/i })).toBeDisabled();
  await input.press("Enter");
  await expect(input).toHaveValue(pr);
  await expect(review).toBeHidden();
  await expect(page.locator("html")).toHaveJSProperty("scrollWidth", viewport?.width);

  await page.keyboard.press("Tab");
  await expect(demo).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(review.getByText("Mock review")).toBeVisible();
  await expect(review.getByText("src/cart.ts")).toBeVisible();
  await expect(review.getByText("+ if (qty >= 0) {")).toBeVisible();
  const close = review.getByRole("button", { name: /close/i });
  await expect(close).toBeFocused();
  const sample = await review.innerText();

  await page.keyboard.press("Tab");
  const toggle = review.getByRole("button", { name: /suggested fix/i });
  const fix = review.getByText("if (qty > 0) {", { exact: true });
  await expect(toggle).toBeFocused();
  await expect(fix).toBeHidden();
  await page.keyboard.press("Space");
  await expect(toggle).toHaveAttribute("aria-expanded", "true");
  await expect(fix).toBeVisible();
  await expect(page.locator("html")).toHaveJSProperty("scrollWidth", viewport?.width);
  await page.keyboard.press("Enter");
  await expect(fix).toBeHidden();
  await page.keyboard.press("Escape");
  await expect(demo).toBeFocused();
  await expect(input).toHaveValue(pr);

  await context.setOffline(true);
  if (hasTouch) await demo.tap();
  else await demo.click();
  await expect(review).toHaveText(sample, { useInnerText: true });
  await toggle.click();
  await expect(fix).toBeVisible();
  await close.click();
  await expect(demo).toBeFocused();
  await expect(page).toHaveURL(home.href);
  expect(blocked).toEqual([]);
});
