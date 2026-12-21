import asyncio,json
from playwright.async_api import async_playwright
C="us ca fr au rs si gr de es hr lt lv it tr ng cm ss sd sn cd cg br ar do pr mx bs jm jp cn il ge me ba ua ru cz pl fi se no dk nl be ch at gb gb-eng gb-sct nz ph ve lc ht eg ml gn cv ao ga ci gh ke ug tz tn ma dz uy co pa vi pt ee is ie mk bg ro by kz hu sk tw kr in lb ir cu tt bb vc gw bf td cf ne mz zw za sz er et gm sl lr bj tg mg cr gt hn sv ni bo cl pe ec py".split()
cols=12;W,H=96,64
html='<html><body style="margin:0;background:transparent"><div style="display:grid;grid-template-columns:repeat(%d,%dpx);grid-auto-rows:%dpx">'%(cols,W,H)
html+=''.join('<img src="file:///tmp/fi/package/flags/4x3/%s.svg" style="width:%dpx;height:%dpx;object-fit:cover;display:block">'%(c,W,H) for c in C)+'</div></body></html>'
open('flags/f.html','w').write(html)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':cols*W,'height':((len(C)+cols-1)//cols)*H})
        await pg.goto('file:///home/claude/nba/v36/flags/f.html');await pg.wait_for_timeout(800)
        await pg.screenshot(path='flags/flags.png',omit_background=True);await b.close()
asyncio.run(main())
json.dump(C,open('flags/codes.json','w'))
from PIL import Image
im=Image.open('flags/flags.png');im.save('flags.webp','WEBP',quality=86,method=6)
import os;print(len(C),im.size,os.path.getsize('flags.webp'))
