"""Verify release ZIP contents and version validation in an isolated folder."""
from pathlib import Path
import hashlib
import importlib.util
import re
import shutil
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('package', ROOT / 'tools/package.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / 'HunterLens', self.root / 'HunterLens')
        (self.root / 'tools').mkdir()
        shutil.copy(ROOT / 'tools/source_manifest.json', self.root / 'tools/source_manifest.json')
        module.ROOT, module.ADDON, module.DIST = self.root, self.root / 'HunterLens', self.root / 'dist'
        self.version = re.search(r'^## Version:\s*(.+)$', (module.ADDON / 'HunterLens.toc').read_text(), re.M)[1].strip()

    def tearDown(self):
        self.temp.cleanup()

    def test_installable_zip_contains_toc_sources_and_license_notices(self):
        module.package('v' + self.version)
        with ZipFile(module.DIST / 'HunterLens.zip') as archive:
            toc = archive.read('HunterLens/HunterLens.toc').decode()
            for file in toc.splitlines():
                file = file.strip()
                if file and not file.startswith('#'):
                    self.assertEqual(archive.read('HunterLens/' + file), (module.ADDON / file).read_bytes())
            self.assertIn('HunterLens/LICENSE', archive.namelist())
            self.assertIn('HunterLens/TrueshotLodge-LICENSE.txt', archive.namelist())
            self.assertIn('HunterLens/ForeverHunterPets-LICENSE.txt', archive.namelist())
            self.assertFalse(any('/tests/' in p or '/.tools/' in p for p in archive.namelist()))
        for line in (module.DIST / 'SHA256SUMS.txt').read_text().splitlines():
            digest, filename = line.split('  ', 1)
            self.assertEqual(digest, hashlib.sha256((module.DIST / filename).read_bytes()).hexdigest())

    def test_mismatched_tag_is_rejected_before_packaging(self):
        with self.assertRaises(ValueError): module.package('v999.0.0')
        self.assertFalse(module.DIST.exists())


if __name__ == '__main__': unittest.main()
