import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        h = await (await b.new_context()).new_page(); errs=[]; h.on('pageerror', lambda e: errs.append(str(e)))
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=LT1&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        S = lambda t: h.evaluate("t => window._client.send({r:'say',text:t})", t)
        await S('/goto ludo'); await S('/ludo seat red me'); await S('/ludo seat blue bot'); await h.wait_for_timeout(300)
        T = lambda: h.evaluate("() => window._client.world.settings.ludoSeats.turn")
        for i in range(40):
            if await T() == 'r': break
            await h.wait_for_timeout(500)
        die = await h.evaluate("() => { for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.tag && i.tag.dice) return [k, i.u]; }")
        x,y = map(int, die[0].split(','))
        roll = lambda: h.evaluate(f"() => window._client.send({{r:'use', u:{die[1]}, x:{x}, y:{y}}})")
        await h.evaluate("() => { window._origR = Math.random; Math.random = () => 0.1; }")  # always 1
        await roll(); await h.wait_for_timeout(900); print('after 1st miss turn', await T())
        await roll(); await h.wait_for_timeout(1300); print('after 2nd miss turn', await T())
        await h.evaluate("() => { Math.random = window._origR; }")
        print('msgs', await h.evaluate("() => [...document.querySelectorAll('#chatlog div')].slice(-6).map(d=>d.textContent)"))
        print(errs); await b.close()
asyncio.run(main())
