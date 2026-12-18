import asyncio, random
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':1366,'height':820}); errs=[]
        def hook(pg, tag): pg.on('pageerror', lambda e: errs.append(tag+' '+str(e))); pg.on('console', lambda m: errs.append(tag+' '+m.text) if m.type=='error' and '404' not in m.text else None)
        h = await ctx.new_page(); hook(h,'H'); await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=V9&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        g = await ctx.new_page(); hook(g,'K'); await g.goto('http://localhost:8765/index.html?auto=join&net=bc&code=V9&name=Kumpel'); await h.wait_for_timeout(4000)
        for pg in [h,g]: await pg.evaluate("""() => { const orig = window._client.ui.onGameState; window._client.ui.onGameState = (op) => { (window._gs = window._gs || {})[op.g] = op; orig(op); }; window._chat=[]; const oc = window._client.ui.chat; window._client.ui.chat = (t,c) => { window._chat.push(t); oc(t,c); }; }""")
        S = lambda pg, m: pg.evaluate('m => window._client.send(m)', m)
        GS = lambda pg, gg: pg.evaluate('g => (window._gs||{})[g] || null', gg)
        for pg in [h,g]: await S(pg, {'r':'say','text':'/goto rps'}); await S(pg, {'r':'game','g':'rps','a':'join'})
        await h.wait_for_timeout(400); await S(h, {'r':'game','g':'rps','a':'start'}); await h.wait_for_timeout(500)
        for rnd in range(40):
            op = await GS(h,'rps')
            if not op.get('running'): print('rps human', rnd, op.get('note')); break
            for pg in [h,g]: await S(pg, {'r':'game','g':'rps','a':'pick','pick':random.choice(['rock','paper','scissors'])})
            await h.wait_for_timeout(500)
        await S(g, {'r':'game','g':'rps','a':'leave'}); await h.wait_for_timeout(300)
        await S(h, {'r':'game','g':'rps','a':'addbot'}); await h.wait_for_timeout(300); await S(h, {'r':'game','g':'rps','a':'start'}); await h.wait_for_timeout(500)
        for rnd in range(40):
            op = await GS(h,'rps')
            if not op.get('running'): print('rps bot', rnd, op.get('note')); break
            await S(h, {'r':'game','g':'rps','a':'pick','pick':'rock'}); await h.wait_for_timeout(1800)
        await h.screenshot(path='/home/claude/shots/rps.png')
        print('ERRORS', errs)
        await b.close()
asyncio.run(main())
