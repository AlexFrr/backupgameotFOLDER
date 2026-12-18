import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(); errs=[]
        h = await ctx.new_page(); h.on('pageerror', lambda e: errs.append(str(e)))
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=NM1&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        g = await ctx.new_page(); g.on('pageerror', lambda e: errs.append('G'+str(e)))
        await g.goto('http://localhost:8765/index.html?auto=join&net=bc&code=NM1&name=Bob&fresh=1'); await g.wait_for_timeout(4000)
        await g.click('#btnSettings'); await g.fill('#setName', 'Taeran'); await g.click('#setNameBtn'); await g.wait_for_timeout(800)
        print('host sees', await h.evaluate("() => [...window._client.world.creatures.values()].map(c=>c.name)"), 'guest stored', await g.evaluate("() => localStorage.getItem('th_name')"))
        await g.evaluate("() => window._client.send({r:'say',text:'/name Alex'})"); await g.wait_for_timeout(500)
        print('dup refused', await h.evaluate("() => [...window._client.world.creatures.values()].map(c=>c.name)"))
        print(errs); await b.close()
asyncio.run(main())
