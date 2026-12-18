import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        h = await (await b.new_context(viewport={'width':1400,'height':850})).new_page(); errs=[]; h.on('pageerror', lambda e: errs.append(str(e)))
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=RU1&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        await h.click('#btnGamesMenu'); await h.wait_for_timeout(300)
        n = await h.evaluate("() => [...document.querySelectorAll('.gmcard')].filter(c => ![...c.querySelectorAll('button')].some(b=>b.textContent==='Rules')).length")
        print('cards without rules button', n)
        await h.evaluate("() => { const c=[...document.querySelectorAll('.gmcard')].find(c=>c.querySelector('.gmname').textContent==='Ludo'); [...c.querySelectorAll('button')].find(b=>b.textContent==='Rules').click(); }")
        await h.wait_for_timeout(300); print(await h.evaluate("() => document.getElementById('rulesTitle').textContent + ' | ' + document.getElementById('rulesBody').textContent.slice(0,80)"))
        await h.screenshot(path='/home/claude/shots/rules.png')
        await h.click('#rulesClose'); await h.click('#gmClose')
        missing = await h.evaluate("async () => { const m = await import('./js/rules.js'); return [...document.querySelectorAll('.gmcard .gmname')].length; }")
        # UNO window rules
        await h.evaluate("() => window._client.send({r:'game', g:'uno', a:'view'})"); await h.wait_for_timeout(600)
        await h.click('#gwRules'); await h.wait_for_timeout(300); print('window rules:', await h.evaluate("() => document.getElementById('rulesTitle').textContent"))
        await h.click('#rulesClose'); await h.keyboard.type('/rules poker'); await h.keyboard.press('Enter'); await h.wait_for_timeout(300); print('cmd:', await h.evaluate("() => document.getElementById('rulesTitle').textContent"))
        print(errs); await b.close()
asyncio.run(main())
