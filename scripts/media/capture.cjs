// Capture only public, signed-out pages in temporary browser contexts.
const { chromium } = require('playwright');
const sharp = require('sharp');
const path = require('node:path');
const fs = require('node:fs');
const os = require('node:os');
const { execFileSync } = require('node:child_process');

const site = 'https://codeanvil-gamma.vercel.app/';
const frames = [], delay = [];

async function record(page, clip, ms) {
  const input = await page.screenshot({ clip });
  const pixels = await sharp(input).resize(1024, 566).removeAlpha().raw().toBuffer();
  frames.push(pixels);
  delay.push(ms);
}

async function visit(browser, url, height, scale) {
  const page = await browser.newPage({
    viewport: { width: 1280, height }, deviceScaleFactor: scale,
    acceptDownloads: false, colorScheme: 'dark'
  });
  const response = await page.goto(url, { waitUntil: 'domcontentloaded' });
  if (!response.ok() || !page.url().startsWith(site)) throw Error('Unexpected CodeAnvil response');
  await page.evaluate(() => document.fonts.ready);
  return page;
}

async function capture() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'codeanvil-'));
  const output = process.argv[2] || 'candidate';
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const home = await visit(browser, site, 708, .8);
    await home.getByText('Enter the Forge', { exact: true }).first().waitFor();
    await home.waitForTimeout(2000);
    await sharp(await home.screenshot()).webp({ quality: 96 }).toFile(path.join(dir, 'cover.webp'));
    for (let i=0; i<29; i++) await record(home, undefined, i===28 ? 870 : i===0 ? 520 : 110);
    await home.close();

    const lab = await visit(browser, site+'#/lab/bubble-sort', 1350, 1);
    await lab.getByText('Use Device voice', {exact:true}).click({timeout:10000});
    const dismiss = lab.getByText('Not now', {exact:true});
    if (await dismiss.isVisible()) await dismiss.click();
    const next = lab.getByRole('button', {name:'Next step', exact:true});
    await next.waitFor();
    await lab.waitForTimeout(1800);
    const clip = {x:120, y:310, width:1126, height:623};
    await record(lab,clip,520);
    for (let step=0; step<9; step++) {
      await next.click();
      await lab.mouse.move(10,30);
      for (let n=0; n<6; n++) {
        await record(lab,clip,step===8 && n===5 ? 870 : 148);
        await lab.waitForTimeout(30);
      }
    }
    const raw = {width:1024,height:566*frames.length,channels:3,pageHeight:566};
    const animation = path.join(dir,'codeanvil.webp');
    await sharp(Buffer.concat(frames), {raw}).webp({quality:86,effort:4,loop:0,delay}).toFile(animation);
    const meta = await sharp(animation,{animated:true}).metadata();
    if (meta.pages < 20 || meta.pageHeight !== 566) throw Error('Incomplete animation');
    execFileSync(process.execPath,[path.join(__dirname,'frames.cjs'),dir,output]);
    console.log('Demo ready for review in',output);
  } finally {
    await browser.close();
    fs.rmSync(dir,{recursive:true,force:true});
  }
}
capture().catch(error=>{console.error(error);process.exitCode=1});
