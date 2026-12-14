"""Lay out the two axial views rendered by detail-art006.py."""
import sys
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path

work=Path(sys.argv[1])
result=Image.new('RGB',(1490,780),'#eef3f3')
draw=ImageDraw.Draw(result)
def font(size,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if bold else 'segoeui.ttf'),size)
draw.text((36,22),'ART003   /   upevnění vidlice dvěma ART006',font=font(37,True),fill='#163c3b')
draw.text((38,83),'Pohled zvenku v ose šroubů  •  Rozpad 0  •  hlavy M4 jsou zvýrazněné zlatě',font=font(23),fill='#365352')
for n,label in enumerate(['Pravá vidlice   X+','Levá vidlice   X−']):
    x=26+735*n
    draw.rounded_rectangle((x,143,x+703,702),radius=12,fill='white')
    draw.text((x+15,153),label,font=font(26,True),fill='#153938')
    view=Image.open(work/f'{n}.png').convert('RGBA')
    view.thumbnail((640,490),Image.Resampling.LANCZOS)
    result.paste(view,(x+(703-view.width)//2,202),view)
draw.text((37,725),'Rozteč os 12,00 mm. Čelo každé hlavy leží 0,44 mm pod ústím vlastní zápustky.',font=font(23),fill='#365352')
result.save(Path(__file__).resolve().parent/'detail-art006.png')
