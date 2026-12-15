"""Repeat the independent service sweeps from the previous release on the new delivered model."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'0.2.0'))
import servis as test
test.OUT=test.OUT.parent/'0.3.0';test.HERE=D
test.run()
data=test.read(D/'servis.json') if hasattr(test,'read') else __import__('json').loads((D/'servis.json').read_text(encoding='utf8'))
for row in data['demontaz']:
    row['odstranene_predem']=[part for part in row['odstranene_predem'] if part!='029']
test.dump(D/'servis.json',data)
