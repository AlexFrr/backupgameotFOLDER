import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':1300,'height':800}); errs=[]
        h = await ctx.new_page(); h.on('pageerror', lambda e: errs.append(str(e)))
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=LB1&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        h.on('console', lambda m: None)
        await h.evaluate("() => { window._chat=[]; const o=window._client.ui.chat; window._client.ui.chat=(t,c)=>{window._chat.push(t); o(t,c);}; }")
        S = lambda t: h.evaluate("t => window._client.send({r:'say',text:t})", t)
        await S('/goto ludo'); await h.wait_for_timeout(500); await S('/ludo seat red me'); await h.wait_for_timeout(300)
        info = await h.evaluate("""() => { const w=window._client.world; let die, red=[]; for (const [k,t] of w.tiles) for (const i of t) { if (i.tag&&i.tag.dice) die=[k,i.u]; if (i.tag&&i.tag.color==='r') red.push([k,i.u]); } return {die, red}; }""")
        print(info)
        # Stand on the red start: find it via a 6: stand next to house; roll until 6
        dx,dy = map(int, info['die'][0].split(','))
        for i in range(30):
            await h.evaluate(f"() => window._client.send({{r:'use', u:{info['die'][1]}, x:{dx}, y:{dy}}})"); await h.wait_for_timeout(700)
            last = await h.evaluate("() => window._chat.slice(-3)")
            if any('rolled a 6' in x for x in last): break
        await S('/tp 1016 1014'); await h.wait_for_timeout(500); print('me', await h.evaluate('() => [window._client.my.x, window._client.my.y]'))
        k,u = info['red'][0]; x,y = map(int,k.split(','))
        # put myself on red start field: ring cell 0 for red => host-side game
        st = await h.evaluate("() => { const g = window._host ? null : null; return null; }")
        await h.evaluate(f"() => window._client.send({{r:'use', u:{u}, x:{x}, y:{y}}})"); await h.wait_for_timeout(1500)
        print('chat', await h.evaluate("() => window._chat.slice(-5)"))
        print('red now', await h.evaluate("() => { const w=window._client.world; const o=[]; for (const [k,t] of w.tiles) for (const i of t) if (i.tag&&i.tag.color==='r') o.push(k); return o; }"))
        print(errs); await b.close()
asyncio.run(main())
