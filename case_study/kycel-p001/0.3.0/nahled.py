import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'0.1.0'))
import nahledy
nahledy.D=D;nahledy.MOUNT=nahledy.MOUNT.parent/'0.3.0'
nahledy.build()
