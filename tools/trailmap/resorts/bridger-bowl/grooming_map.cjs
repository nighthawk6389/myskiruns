// Save Bridger Bowl's grooming map (an SVG its page draws in the browser) for grooming_map.py.
//
//   PLAYWRIGHT_PATH=$(npm root -g)/playwright node tools/trailmap/resorts/bridger-bowl/grooming_map.cjs work/bridger-bowl/grooming.svg
//
// PIN: the agent proxy's key, as in tools/trailmap/fetch_pdf.cjs.
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const { execSync } = require('child_process');
const fs = require('fs');

const CA = '/root/.ccr/agent-proxy-ca.crt';
const PIN = process.env.PIN || (fs.existsSync(CA) ? execSync(`openssl x509 -in ${CA} -pubkey -noout | openssl pkey -pubin `
  + '-outform der | openssl dgst -sha256 -binary | base64').toString().trim() : '');

(async () => {
  const browser = await chromium.launch({ args: PIN ? [`--ignore-certificate-errors-spki-list=${PIN}`] : [] });
  try {
    const page = await browser.newPage();
    await page.goto('https://bridgerbowl.com/weather/grooming-report', { waitUntil: 'domcontentloaded', timeout: 60000 });
    await page.waitForSelector('svg.grooming-map path[id^=trail_path_]', { state: 'attached', timeout: 30000 });
    const svg = await page.evaluate(() => document.querySelector('svg.grooming-map').outerHTML);
    fs.writeFileSync(process.argv[2], svg);
    console.log(svg.length, 'characters ->', process.argv[2]);
  } finally {
    await browser.close();
  }
})();
