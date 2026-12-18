import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        h = await (await b.new_context(viewport={'width':1400,'height':850})).new_page()
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=SP2&name=Vitta Dominando&fresh=1'); await h.wait_for_timeout(6000)
        for t in ['1','2','3','4']:
            await h.keyboard.type(t); await h.keyboard.press('Enter'); await h.wait_for_timeout(150)
        await h.locator('#view').screenshot(path='/home/claude/shots/speech4.png')
        await h.keyboard.press('ArrowRight'); await h.wait_for_timeout(300); await h.keyboard.press('ArrowRight'); await h.wait_for_timeout(300)
        await h.keyboard.type('hello there'); await h.keyboard.press('Enter'); await h.wait_for_timeout(200)
        await h.locator('#view').screenshot(path='/home/claude/shots/speech1.png')
        await b.close()
asyncio.run(main())
