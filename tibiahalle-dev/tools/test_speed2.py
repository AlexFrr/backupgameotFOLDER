import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':1200,'height':800})
        h = await ctx.new_page(); await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=SPX&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        await h.evaluate("""() => { const H=window._host; H._why={}; const oe=H.emit.bind(H); H.emit=(op,pid)=>{ if(op.t==='pos'&&pid!==undefined){ const c=H.world.creatures.get(op.id); const k=(c&&performance.now()<(c.nextMove||0)-90)?'rate':'block'; H._why[k]=(H._why[k]||0)+1; } return oe(op,pid); }; }""")
        g = await ctx.new_page(); await g.goto('http://localhost:8765/index.html?auto=join&net=bc&code=SPX&name=Bob&fresh=1'); await g.wait_for_timeout(5000)
        await g.evaluate("() => window._client.send({r:'say',text:'/goto fussball'})"); await g.wait_for_timeout(800)
        await g.evaluate("() => window._client.send({r:'say',text:'/tp 1040 1030'})"); await g.wait_for_timeout(800)
        s0 = await g.evaluate("() => [window._client.my.x, window._client.my.y]")
        await g.bring_to_front(); await g.keyboard.down('ArrowDown'); await g.wait_for_timeout(1500); await g.keyboard.up('ArrowDown'); await g.wait_for_timeout(400)
        s1 = await g.evaluate("() => [window._client.my.x, window._client.my.y]")
        print('moved', s0, s1, 'why', await h.evaluate("() => window._host._why"), 'stepMs', await g.evaluate("() => window._client.world.settings.stepMs"))
        await b.close()
asyncio.run(main())
