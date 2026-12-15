from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'0.5.0'))
import nahledy
nahledy.D=D;nahledy.FILES={'002':D.parents[2]/'completation/sestava-002-holen-s08/0.6.0/sestava.blend'}
nahledy.render()
