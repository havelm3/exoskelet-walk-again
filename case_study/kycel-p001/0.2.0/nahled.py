from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'0.1.0'))
import nahledy
nahledy.D=here
nahledy.MOUNT=nahledy.MOUNT.parent/'0.2.0'
nahledy.build()
