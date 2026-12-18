import asyncio
from playwright.async_api import async_playwright
# board from the screenshot: columns c-1..c6 -> x 0..7, rows r0..r7 -> y 0..7
B = ["....W...",
     "....W...",
     ".BWBW...",
     ".WWB....",
     "..WB....",
     "..BBB...",
     "..BB....",
     "........"]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        h = await (await b.new_context()).new_page(); errs=[]; h.on('pageerror', lambda e: errs.append(str(e)))
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=RV2&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        r = await h.evaluate("""B => { const H=window._host, g=H.games.find(g=>g.id==='reversi'); g.applySkin(H,'stones'); const a=g.area;
          for (let y=a[1];y<=a[3];y++) for (let x=a[0];x<=a[2];x++) { const t=H.world.tile(x,y); for (let i=t.length-1;i>=0;i--) if (t[i].tag&&t[i].tag.zone==='reversi'&&g.kindOf(t[i].id)) t.splice(i,1); }
          for (let y=0;y<8;y++) for (let x=0;x<8;x++) { const ch=B[y][x]; if (ch==='.') continue; H.world.tile(a[0]+x,a[1]+y).push({u:900000+y*8+x, id: ch==='W'?100045:100046, tag:{zone:'reversi'}}); }
          const fb = g.flipsFor(H, a[0]+2, a[1]+1, 'b').length, fw = g.flipsFor(H, a[0]+2, a[1]+1, 'a').length;
          const kinds = [g.kindOf(100045), g.kindOf(100046)];
          return {fb, fw, kinds, area:a}; }""", B)
        print(r); print(errs); await b.close()
asyncio.run(main())
