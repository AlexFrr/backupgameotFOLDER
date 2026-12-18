import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':1500,'height':850}); errs=[]
        h = await ctx.new_page(); h.on('pageerror', lambda e: errs.append(str(e)))
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=LS1&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        g = await ctx.new_page(); g.on('pageerror', lambda e: errs.append('G'+str(e)))
        await g.goto('http://localhost:8765/index.html?auto=join&net=bc&code=LS1&name=Bob&fresh=1'); await g.wait_for_timeout(5000)
        S = lambda pg,t: pg.evaluate("t => window._client.send({r:'say',text:t})", t)
        await S(h,'/goto ludo'); await S(g,'/goto ludo'); await h.wait_for_timeout(500)
        await S(h,'/ludo seat blue bot'); await S(h,'/ludo seat green bot'); await h.wait_for_timeout(300)
        await S(h,'/ludo seat red me'); await S(h,'/ludo seat yellow Bob'); await h.wait_for_timeout(500)
        seats = lambda pg: pg.evaluate("() => window._client.world.settings.ludoSeats")
        print('seats', await seats(g))
        # wait until it's a human turn, check bots wait
        for i in range(40):
            L = await seats(h)
            if L['turn'] in ('r','y'): break
            await h.wait_for_timeout(500)
        t0 = L['turn']; await h.wait_for_timeout(4000); L2 = await seats(h)
        print('human turn', t0, 'after 4s still', L2['turn'], 'banner', await h.evaluate("() => document.getElementById('turnBanner').textContent"), '| guest banner', await g.evaluate("() => document.getElementById('turnBanner').textContent"))
        print('panel rows', await h.evaluate("() => [...document.querySelectorAll('.lseat .lsname')].map(x=>x.textContent)"))
        # the player whose turn it is rolls via die
        pg = h if t0=='r' else g
        die = await pg.evaluate("() => { for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.tag && i.tag.dice) return [k, i.u]; }")
        x,y = map(int, die[0].split(','))
        await pg.evaluate(f"() => window._client.send({{r:'use', u:{die[1]}, x:{x}, y:{y}}})"); await pg.wait_for_timeout(5000)
        print('after roll turn', (await seats(h))['turn'])
        await S(pg,'/ludo skip'); await h.wait_for_timeout(500); print('after skip', (await seats(h))['turn'])
        await h.screenshot(path='/home/claude/shots/ludoseat.png')
        print('ERR', errs)
        await b.close()
asyncio.run(main())
