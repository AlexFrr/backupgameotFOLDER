import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':1200,'height':800})
        h = await ctx.new_page(); await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=SPD&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        g = await ctx.new_page(); await g.goto('http://localhost:8765/index.html?auto=join&net=bc&code=SPD&name=Bob&fresh=1'); await g.wait_for_timeout(5000)
        await g.evaluate("() => { window._corr=0; const c=window._client; const o=c.handle? null:null; const orig=c.world.apply.bind(c.world); c.world.apply=(op)=>{ if(op.t==='pos'&&op.id===c.me) window._corr++; return orig(op); }; }")
        await h.evaluate("() => window._client.send({r:'say',text:'/tp Bob'})")
        await g.evaluate("() => window._client.send({r:'say',text:'/goto fussball'})"); await g.wait_for_timeout(800)
        s0 = await g.evaluate("() => [window._client.my.x, window._client.my.y]")
        await g.bring_to_front(); await g.keyboard.down('ArrowRight'); await g.wait_for_timeout(2200); await g.keyboard.up('ArrowRight'); await g.wait_for_timeout(400)
        s1 = await g.evaluate("() => [window._client.my.x, window._client.my.y]")
        hv = await h.evaluate("() => { const c=[...window._client.world.creatures.values()].find(c=>c.name==='Bob'); return [c.x,c.y]; }")
        print('guest moved', s0, '->', s1, 'host sees', hv, 'corrections', await g.evaluate("() => window._corr"))
        await b.close()
asyncio.run(main())
