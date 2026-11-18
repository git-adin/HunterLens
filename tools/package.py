"""Build installable ZIPs containing exactly AddOns/HunterLens's contents."""
import hashlib
import argparse
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
ADDON = ROOT / 'HunterLens'
DIST = ROOT / 'dist'


def package(tag=None):
    version = re.search(r'^## Version:\s*(.+)$', (ADDON / 'HunterLens.toc').read_text(), re.M)[1].strip()
    if tag is not None and tag != 'v' + version:
        raise ValueError('Release tag must match TOC version v' + version)
    DIST.mkdir(exist_ok=True)
    required = {'HunterLens.toc', 'Core.lua', 'Observe.lua', 'Learned.lua', 'Data.lua', 'README.md', 'SOURCES.md',
                'LICENSE', 'TrueshotLodge-LICENSE.txt', 'ForeverHunterPets-LICENSE.txt'}
    assert {p.name for p in ADDON.iterdir() if p.is_file()} == required
    paths = [DIST / 'HunterLens.zip', DIST / ('HunterLens-' + version + '.zip')]
    for path in paths:
        with ZipFile(path, 'w', ZIP_DEFLATED) as z:
            for name in sorted(required): z.write(ADDON / name, 'HunterLens/' + name)
            z.write(ROOT / 'tools/source_manifest.json', 'HunterLens/source_manifest.json')
        with ZipFile(path) as z:
            assert z.testzip() is None
            assert 'HunterLens/HunterLens.toc' in z.namelist()
            assert len(z.namelist()) == len(required) + 1
        print(path)
    (DIST / 'SHA256SUMS.txt').write_text(''.join(
        hashlib.sha256(p.read_bytes()).hexdigest() + '  ' + p.name + '\n' for p in paths))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tag', help='Verify release tag matches the TOC version')
    package(parser.parse_args().tag)
