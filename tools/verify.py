#!/usr/bin/env python3
"""로컬/라이브 페이지를 모바일·데스크톱으로 열어 렌더링·이미지·링크·콘솔 오류를 점검한다."""
import sys, json, re
from playwright.sync_api import sync_playwright

url = sys.argv[1]
out = sys.argv[2]
label = sys.argv[3] if len(sys.argv) > 3 else 'run'

viewports = {
    'desktop': {'width': 1280, 'height': 800},
    'mobile': {'width': 390, 'height': 844},
}

report = {'url': url, 'errors': [], 'console': [], 'failed_requests': [], 'views': {}}

with sync_playwright() as p:
    browser = p.chromium.launch()
    for name, vp in viewports.items():
        ctx = browser.new_context(viewport=vp, device_scale_factor=2 if name == 'mobile' else 1,
                                  is_mobile=(name == 'mobile'), has_touch=(name == 'mobile'),
                                  user_agent=('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 '
                                              '(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1') if name == 'mobile' else None)
        page = ctx.new_page()
        console = []
        page.on('console', lambda m: console.append({'type': m.type, 'text': m.text}) if m.type in ('error', 'warning') else None)
        page.on('pageerror', lambda e: report['errors'].append(str(e)))
        page.on('requestfailed', lambda r: report['failed_requests'].append({'url': r.url, 'error': str(r.failure)}))
        page.on('response', lambda r: report['failed_requests'].append({'url': r.url, 'status': r.status}) if r.status >= 400 else None)

        page.goto(url, wait_until='networkidle', timeout=60000)
        page.wait_for_timeout(1200)
        # scroll through to trigger lazy images + reveals
        h = page.evaluate('document.body.scrollHeight')
        y = 0
        while y < h:
            page.evaluate(f'window.scrollTo(0,{y})')
            page.wait_for_timeout(180)
            y += 600
            h = page.evaluate('document.body.scrollHeight')
        page.evaluate('window.scrollTo(0,0)')
        page.wait_for_timeout(700)

        info = page.evaluate('''() => {
            const imgs = [...document.images].map(i => ({src: i.currentSrc || i.src, w: i.naturalWidth, h: i.naturalHeight, alt: i.alt}));
            const links = [...document.querySelectorAll('a[href]')].map(a => ({href: a.href, text: a.textContent.trim().slice(0,40)}));
            return {
                title: document.title,
                desc: document.querySelector('meta[name=description]')?.content || '',
                h1: [...document.querySelectorAll('h1')].map(e=>e.textContent.trim()),
                docHeight: document.body.scrollHeight,
                docWidth: document.documentElement.scrollWidth,
                viewportWidth: window.innerWidth,
                horizontalOverflow: document.documentElement.scrollWidth - window.innerWidth,
                imgTotal: imgs.length,
                imgBroken: imgs.filter(i => !i.w || !i.h),
                imgs, links,
                sections: [...document.querySelectorAll('section[id], main span[id]')].map(s=>s.id),
            };
        }''')
        report['views'][name] = info
        report['console'].extend([dict(c, view=name) for c in console])

        page.screenshot(path=f'{out}/{label}-{name}-top.png')
        page.evaluate('window.scrollTo(0,0)')
        page.wait_for_timeout(300)
        page.screenshot(path=f'{out}/{label}-{name}-full.png', full_page=True)

        ctx.close()
    browser.close()

print(json.dumps(report, ensure_ascii=False, indent=1)[:12000])
