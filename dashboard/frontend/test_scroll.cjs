const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch({ 
    headless: true,
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1200, height: 600 });
  
  await page.goto('http://localhost:5174', { waitUntil: 'networkidle2' });
  await new Promise(r => setTimeout(r, 2000));
  
  // Click Sessions in activity bar
  await page.$eval('button[aria-label="Session"]', btn => btn.click());
  await new Promise(r => setTimeout(r, 1500));
  
  // Click session "12"
  await page.evaluate(() => {
    const buttons = document.querySelectorAll('button');
    for (const btn of buttons) {
      if (btn.innerText.includes('12') && (btn.innerText.includes('Prep') || btn.innerText.includes('Encode'))) {
        btn.click();
        break;
      }
    }
  });
  await new Promise(r => setTimeout(r, 2000));
  
  // Screenshot before scroll
  await page.screenshot({ path: '/tmp/scroll-before.png', fullPage: false });
  
  // Test scroll
  const scrollResult = await page.evaluate(() => {
    const scrollable = document.querySelector('.overflow-y-auto');
    if (scrollable) {
      const before = scrollable.scrollTop;
      const canScroll = scrollable.scrollHeight > scrollable.clientHeight;
      scrollable.scrollTop = 500;
      return {
        found: true,
        scrollHeight: scrollable.scrollHeight,
        clientHeight: scrollable.clientHeight,
        scrollBefore: before,
        scrollAfter: scrollable.scrollTop,
        canScroll
      };
    }
    return { found: false };
  });
  
  console.log('Scroll test result:', JSON.stringify(scrollResult, null, 2));
  
  await new Promise(r => setTimeout(r, 300));
  await page.screenshot({ path: '/tmp/scroll-after.png', fullPage: false });
  
  if (scrollResult.canScroll && scrollResult.scrollAfter > 0) {
    console.log('✓ PASS: Scroll is working!');
  } else if (!scrollResult.canScroll) {
    console.log('⚠ Content fits without scrolling');
  } else {
    console.log('✗ FAIL: Scroll not working');
  }
  
  await browser.close();
})();
