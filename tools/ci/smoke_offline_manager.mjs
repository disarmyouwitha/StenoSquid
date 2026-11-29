// Open the HTML extracted from the shipping ZIP, not the development page.
import assert from "node:assert/strict";
import {realpathSync} from "node:fs";
import {createRequire} from "node:module";
import {pathToFileURL} from "node:url";

const html = process.argv[2];
assert.ok(html, "Usage: node tools/ci/smoke_offline_manager.mjs <StenoSquidManager.html>");
const url = pathToFileURL(realpathSync(html)).href;
const require = createRequire(import.meta.url);
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

const browser = await chromium.launch();
try {
  const context = await browser.newContext({offline: true, serviceWorkers: "block"});
  // Also catch attempted HTTP(S) loads, even if the page tolerates a failure.
  const networkRequests = [];
  await context.route(/^https?:/i, (route) => {
    networkRequests.push(route.request().url());
    return route.abort();
  });

  const page = await context.newPage();
  const pageErrors = [];
  page.on("pageerror", (error) => pageErrors.push(error.message));
  await page.goto(url, {waitUntil: "load", timeout: 15_000});
  try {
    await page.waitForFunction(() => {
      const connect = document.querySelector("#refresh");
      const status = document.querySelector("#status");
      // The static markup already has a Connect button. This status is only
      // set after the real JS backend completes its initial disconnected job.
      return connect?.textContent.trim() === "Connect" && !connect.disabled &&
        status?.dataset.error === "false" && status.textContent.startsWith("Plug in your left half");
    }, null, {timeout: 5_000});
  } catch (error) {
    const status = await page.locator("#status").textContent({timeout: 1_000}).catch(() => "(missing)");
    throw new Error(
      `Offline Manager did not initialize. Status: ${status}; page errors: ${JSON.stringify(pageErrors)}; ` +
      `network requests: ${JSON.stringify(networkRequests)}`,
      {cause: error},
    );
  }

  assert.deepEqual(pageErrors, [], "Offline Manager raised an uncaught browser error");
  assert.deepEqual(networkRequests, [], "Offline Manager attempted to access the network");
  console.log("PASS: packaged StenoSquid Manager initialized from disk with networking off");
} finally {
  await browser.close();
}
