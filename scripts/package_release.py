"""Package tracked application files; no device access or network."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

root=Path(__file__).resolve().parents[1]
version=json.loads((root/'package.json').read_text(encoding='utf-8'))['version']
out=root/'test-results/releases';out.mkdir(parents=True,exist_ok=True)
name=f'atmos-pixel-studio-v{version}'
files=subprocess.check_output(['git','ls-files','-z'],cwd=root).decode().split('\0')
with zipfile.ZipFile(out/f'{name}.zip','w',zipfile.ZIP_DEFLATED) as z:
 for relative in filter(None,files):
  if relative.startswith(('research/','test-results/','.env','.github/')):continue
  if relative.startswith('scripts/') and Path(relative).name not in {'generate_presets.py','generate_malaysia40.py','generate_expansion140.py','legacy-names.json','package_release.py'}:continue
  z.write(root/relative,f'{name}/{relative}')
for asset in ('new-140-presets.zip','atmos-200-presets.zip'):
 (out/asset).write_bytes((root/'public/presets'/asset).read_bytes())
lines=[]
for asset in (f'{name}.zip','new-140-presets.zip','atmos-200-presets.zip'):
 data=(out/asset).read_bytes();lines.append(f'{hashlib.sha256(data).hexdigest()}  {asset}')
 print(f'{asset}: {len(data):,} bytes')
(out/'SHA256SUMS.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
