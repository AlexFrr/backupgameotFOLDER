import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        h = await (await b.new_context(viewport={'width':1400,'height':850})).new_page(); errs=[]; h.on('pageerror', lambda e: errs.append(str(e)))
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=KY1&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        P = lambda: h.evaluate("() => [window._client.my.x, window._client.my.y]")
        await h.mouse.click(600, 300); await h.wait_for_timeout(600)
        print('focus after map click', await h.evaluate("() => document.activeElement.id"))
        p0 = await P(); await h.keyboard.type('wasd hello'); await h.wait_for_timeout(300); print('pos same', p0, await P(), 'chat=', await h.evaluate("() => document.getElementById('chatin').value"))
        await h.keyboard.press('Enter'); await h.wait_for_timeout(300)
        print('after enter focus', await h.evaluate("() => document.activeElement.id"), 'chatin empty', await h.evaluate("() => document.getElementById('chatin').value===''"))
        await h.keyboard.type('second'); await h.keyboard.press('Enter'); await h.wait_for_timeout(300)
        print('log', await h.evaluate("() => [...document.querySelectorAll('#chatlog div')].slice(-2).map(d=>d.textContent)"))
        p0 = await P(); await h.keyboard.down('ArrowRight'); await h.wait_for_timeout(400); await h.keyboard.up('ArrowRight'); await h.wait_for_timeout(300); print('arrow walk', p0, await P())
        await h.keyboard.type('hey'); await h.keyboard.down('ArrowDown'); await h.wait_for_timeout(300); await h.keyboard.up('ArrowDown'); await h.wait_for_timeout(200)
        print('typed+walk', await P(), await h.evaluate("() => document.getElementById('chatin').value")); await h.keyboard.press('Enter')
        await h.wait_for_timeout(300); await h.locator('#view').screenshot(path='/home/claude/shots/keys.png')
        await h.click('#btnName'); await h.wait_for_timeout(300); print('name focus', await h.evaluate("() => document.activeElement.id"))
        print(errs); await b.close()
asyncio.run(main())
