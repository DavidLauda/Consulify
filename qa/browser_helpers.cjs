// Observe the actual final render; do not disable animations or change control state.
async function waitForVisuals(page) {
  await page.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all([...document.images].filter(img => !img.complete).map(img =>
      new Promise(resolve => {
        img.addEventListener('load', resolve, {once: true});
        img.addEventListener('error', resolve, {once: true});
      })
    ));
  });
  await page.waitForFunction(() => document.getAnimations().every(animation =>
    animation.playState !== 'running' ||
    !Number.isFinite(animation.effect?.getComputedTiming().endTime)
  ), null, {timeout: 10000});
  await page.waitForFunction(() => [...document.querySelectorAll('[data-testid="stAlert"]')].every(alert => {
    let opacity = 1;
    for (let el = alert; el; el = el.parentElement) opacity *= Number(getComputedStyle(el).opacity);
    return opacity >= 0.99;
  }), null, {timeout: 10000});
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
}

module.exports = {waitForVisuals};
