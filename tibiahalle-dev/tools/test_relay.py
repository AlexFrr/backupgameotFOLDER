import asyncio
from playwright.async_api import async_playwright
B='&brokers=ws://localhost:8899'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx1 = await b.new_context(viewport={'width':1200,'height':800}); ctx2 = await b.new_context(viewport={'width':1200,'height':800}); errs=[]
        h = await ctx1.new_page(); h.on('pageerror', lambda e: errs.append('H'+str(e)))
        await h.goto('http://localhost:8765/index.html?auto=host&net=relay&code=RLY123&name=Alex&fresh=1'+B); await h.wait_for_timeout(7000)
        g = await ctx2.new_page(); g.on('pageerror', lambda e: errs.append('G'+str(e)))
        await g.goto('http://localhost:8765/index.html?auto=join&net=relay&code=RLY123&name=Taeran&fresh=1'+B); await g.wait_for_timeout(9000)
        print('guest sees', await g.evaluate("() => window._client && window._client.my ? [window._client.my.name, window._client.world.tiles.size, [...window._client.world.creatures.values()].map(c=>c.name)] : document.getElementById('startErr').textContent"))
        await g.evaluate("() => window._client.send({r:'say',text:'/goto ludo'})"); await g.wait_for_timeout(1500)
        s0 = await g.evaluate("() => [window._client.my.x, window._client.my.y]")
        await g.bring_to_front(); await g.keyboard.down('ArrowDown'); await g.wait_for_timeout(1500); await g.keyboard.up('ArrowDown'); await g.wait_for_timeout(800)
        s1 = await g.evaluate("() => [window._client.my.x, window._client.my.y]")
        hv = await h.evaluate("() => { const c=[...window._client.world.creatures.values()].find(c=>c.name==='Taeran'); return c && [c.x,c.y]; }")
        print('guest walk', s0, s1, 'host sees', hv)
        await g.evaluate("() => window._client.send({r:'say',text:'hello from relay'})"); await h.wait_for_timeout(1500)
        print('host chat has msg', await h.evaluate("() => document.getElementById('console').textContent.includes('hello from relay')"))
        await h.evaluate("() => { for (const c of ['r','b','g','y']) window._client.send({r:'say',text:'/ludo seat '+({r:'red',b:'blue',g:'green',y:'yellow'})[c]+' bot'}); }")
        await h.wait_for_timeout(25000)
        Q = "() => { const o=[]; for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.tag&&i.tag.zone==='ludo'&&i.tag.color) o.push(i.u+'@'+k); return o.sort().join(' '); }"
        a = await h.evaluate(Q); bb = await g.evaluate(Q); print('ludo same on both:', a == bb, len(a))
        await g.evaluate("() => window._resync()"); await g.wait_for_timeout(3000); print('after resync same:', await h.evaluate(Q) == await g.evaluate(Q))
        print('ERR', errs); await b.close()
asyncio.run(main())
