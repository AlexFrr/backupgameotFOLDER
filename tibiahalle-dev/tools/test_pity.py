import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        h = await (await b.new_context()).new_page(); errs=[]; h.on('pageerror', lambda e: errs.append(str(e)))
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=PT1&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        S = lambda t: h.evaluate("t => window._client.send({r:'say',text:t})", t)
        await h.evaluate("() => { Math.random = () => 0.1; }")
        await S('/goto ludo'); await S('/ludo seat red me'); await S('/ludo seat blue bot'); await h.wait_for_timeout(300)
        T = lambda: h.evaluate("() => window._client.world.settings.ludoSeats.turn")
        die = await h.evaluate("() => { for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.tag && i.tag.dice) return [k, i.u]; }")
        x,y = map(int, die[0].split(','))
        for turn in range(5):
            for i in range(60):
                if await T() == 'r': break
                await h.wait_for_timeout(300)
            red = await h.evaluate("() => { const o=[]; for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.tag&&i.tag.color==='r') o.push(k); return o; }")
            print('red turn', turn+1, red)
            for r in range(2):
                await h.evaluate(f"() => window._client.send({{r:'use', u:{die[1]}, x:{x}, y:{y}}})"); await h.wait_for_timeout(900)
                if await T() != 'r': break
            if turn == 3: break
        print([m for m in await h.evaluate("() => [...document.querySelectorAll('#chatlog div')].map(d=>d.textContent)") if 'free' in m])
        print(errs); await b.close()
asyncio.run(main())
