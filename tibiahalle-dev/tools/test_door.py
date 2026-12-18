import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        h = await (await b.new_context(viewport={'width':1300,'height':800})).new_page(); errs=[]; h.on('pageerror', lambda e: errs.append(str(e)))
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=DR1&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        D = lambda: h.evaluate("() => window._client.world.tile(1032,1059).map(i=>i.id)")
        await h.evaluate("() => window._client.send({r:'say',text:'/tp 1034 1059'})"); await h.wait_for_timeout(600)
        print('before', await D(), await h.evaluate("() => [window._client.my.x, window._client.my.y]"))
        await h.keyboard.down('ArrowLeft'); await h.wait_for_timeout(130); 
        print('entering', await D())
        await h.wait_for_timeout(250); await h.keyboard.up('ArrowLeft'); await h.wait_for_timeout(200)
        print('pos', await h.evaluate("() => [window._client.my.x, window._client.my.y]"), 'door', await D())
        await h.locator('#view').screenshot(path='/home/claude/shots/door_open.png')
        await h.wait_for_timeout(2800); print('after 2.8s', await D())
        await h.locator('#view').screenshot(path='/home/claude/shots/door_closed.png')
        # click-walk back through door
        await h.evaluate("() => window._client.walkTo(1035, 1059)"); await h.wait_for_timeout(1500)
        print('walked back', await h.evaluate("() => [window._client.my.x, window._client.my.y]"), 'door', await D()); await h.wait_for_timeout(2500); print('closed again', await D())
        print(errs); await b.close()
asyncio.run(main())
