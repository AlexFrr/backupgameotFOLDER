import asyncio, sys
from playwright.async_api import async_playwright
spots=[tuple(map(int,a.split(','))) for a in sys.argv[1:]]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        h = await (await b.new_context(viewport={'width':1366,'height':820})).new_page()
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=SP1&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        for i,(x,y) in enumerate(spots):
            await h.evaluate(f"() => window._client.send({{r:'say',text:'/tp {x} {y}'}})"); await h.wait_for_timeout(700)
            await h.locator('#view').screenshot(path=f'/home/claude/shots/spot{i}.png')
        await b.close()
asyncio.run(main())
