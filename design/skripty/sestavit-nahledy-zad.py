from pathlib import Path
import tempfile
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent.parent
def sheet(name,prefix,labels,cols):
    images=[Image.open(Path(tempfile.gettempdir())/f"{prefix}-{i}.png").convert("RGB") for i in range(len(labels))]
    w,h=images[0].size;title=62;out=Image.new("RGB",(w*cols,(h+title)*((len(labels)+cols-1)//cols)),(22,32,40))
    draw=ImageDraw.Draw(out);font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",26)
    for i,(label,im) in enumerate(zip(labels,images)):
        x=(i%cols)*w;y=(i//cols)*(h+title);draw.text((x+15,y+10),label,font=font,fill=(238,244,246));out.paste(im,(x,y+title))
    out.save(D/name)
if __name__=="__main__":
    if (Path(tempfile.gettempdir())/"pevny-trup-3.png").exists():
        sheet("nahledy/pevny-trup.png","pevny-trup",("Stoj","23° v kyčlích · stehna stojí","Čelní opory při zapnutí","Odlehčená sestava · rozepnuté pásy"),2)
    if (Path(tempfile.gettempdir())/"pohyblivy-stit-3.png").exists():
        sheet("nahledy/pohyblivy-stit.png","pohyblivy-stit",("Stoj · přední a zadní opora","23° · baterie na pevném rámu","Nosný rám štítu a pánevní stojiny","Vodicí dráhy, dorazy a šroubový pohon"),2)
    if (Path(tempfile.gettempdir())/"bederni-pas-3.png").exists():
        sheet("nahledy/bederni-pas.png","bederni-pas",("Před úpravou · šedý plát pod pásem","Po úpravě · přezka uprostřed křídel","Pevné sedlo a obloukové vedení","Předklon 23° · rozepnutý pás"),2)
    if (Path(tempfile.gettempdir())/"stit-torza-3.png").exists():
        sheet("nahledy/stit-torza.png","stit-torza",("Pevný štít, bederní opora a pásy","Zadní nosič se štítem při stoji","Pravý rámový dok · vyjmutí telefonu","Předklon 23° · pásy rozepnuté"),2)
    if (Path(tempfile.gettempdir())/"zadova-operka-3.png").exists():
        sheet("nahledy/zadova-operka.png","zadova-operka",("Dvě výstelky · pohled od těla","Stoj · opora mezi tělem a packem","Předklon 23° · uvolněná záda","Výstelky sejmuté z pevné opory"),2)
    if (Path(tempfile.gettempdir())/"android-rizeni-3.png").exists():
        sheet("nahledy/android-rizeni.png","android-rizeni",("Telefon pod hrudní přezkou","Odpojení a vyjmutí telefonu","Řídicí uzel nad baterií","Datové trasy k oběma nohám"),2)
    sheet("nahledy/baterie-postroj.png","bat-pack",("Původní sestava","Postroj a společný pack","Vysunutí a sejmuté servisní víko"),3)
    if (Path(tempfile.gettempdir())/"bat-bok-2.png").exists():
        sheet("nahledy/bocni-kryt.png","bat-bok",("Původní boční vstup","Zadní kapsa a překryv","Rozpad · čelo / překryv / kapsa"),3)
    sheet("nahledy/vnitrni-kryty.png","bat-kryt",("Kyčel 27° · odkryto","Kyčel 27° · vnitřní kryt","Koleno 55° · odkryto","Koleno 55° · vnitřní kryt"),2)
    sheet("nahledy/osazena-strana.png","hlavni-nohy",("Pohled zepředu","Pohled zezadu"),2)
