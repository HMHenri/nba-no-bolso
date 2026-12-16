from PIL import Image,ImageDraw
im=Image.open('/mnt/user-data/uploads/3c4f62f0-image.png').convert('RGB');W,H=im.size;print(W,H)
k=W/1659
xs=[70,380,689,998,1307];ys=[355,658,961,1263,1566,1868];cw=282
S=128;out=[]
for r in range(6):
  for c in range(5):
    x0=xs[c]*k;y0=ys[r]*k;w=cw*k
    cx=x0+0.63*w;side=0.60*w;top=y0+0.05*w
    bgc=im.getpixel((int(x0+0.93*w),int(y0+0.06*w)))
    ImageDraw.Draw(im).rectangle((int(x0+4),int(y0+4),int(x0+0.47*w),int(y0+0.53*w)),fill=bgc)
    crop=im.crop((int(cx-side/2),int(top),int(cx+side/2),int(top+side))).resize((S*4,S*4),Image.LANCZOS).convert('RGBA')
    m=Image.new('L',(S*4,S*4),0);ImageDraw.Draw(m).ellipse((0,0,S*4-1,S*4-1),fill=255);crop.putalpha(m)
    out.append(crop.resize((S,S),Image.LANCZOS))
sheet=Image.new('RGBA',(S*6,S*5),(0,0,0,0))
for i,c in enumerate(out):sheet.paste(c,((i%6)*S,(i//6)*S),c)
sheet.save('faces.png');bg=Image.new('RGBA',sheet.size,(245,245,247,255));bg.alpha_composite(sheet);bg.save('faces_light.png')
