"""Submission only repackages a named appendix in a private attempt."""
from pathlib import Path
import tempfile
import json
import unittest
from unittest.mock import patch

from autoresearch import codex_queue as cq, session_publish as publish


class SpeedNoteTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.dst = root/'workspace'
        self.target = Path('autoresearch/runs/sample/speedtest_work')
        self.folder = self.dst/self.target
        self.folder.mkdir(parents=True)
        self.main = self.folder/'NOTE.md'
        self.appendix = self.folder/'PROOF_NOTE.md'
        self.intro = b'# Claim\n[full](PROOF_NOTE.md)\n'
        self.proof = b'# Body\nProof contents\n'
        self.main.write_bytes(self.intro)
        self.appendix.write_bytes(self.proof)
        self.response = root/'response.json'
        self.obj = dict(project_id='sample',status='PARTIAL',proof_note_path=str(self.target/'PROOF_NOTE.md'),
                        open_gaps=['missing endpoint'],genuinely_new_idea=False)
        self.raw = json.dumps(self.obj).encode()
        self.response.write_bytes(self.raw)
        self.item = dict(role='speedtest',project='sample',ticket='t',agent='cli_test',
                         cwd=str(self.dst),response_file=str(self.response),writable=[str(self.target)])
        self.log = self.enterContext(patch.object(cq, 'log'))

    def test_package_and_originals(self):
        cq.package_speed_note(self.item)
        out = json.loads(self.response.read_bytes())
        self.assertEqual(out,{**self.obj,'proof_note_path':str(self.target/'NOTE.md')})
        self.assertIn(self.proof,self.main.read_bytes())
        self.assertEqual(self.appendix.read_bytes(),self.proof)
        archive = self.response.parent/'linked-proof-original'
        self.assertEqual((archive/'response.json').read_bytes(),self.raw)
        self.assertEqual((archive/'NOTE.md').read_bytes(),self.intro)
        self.assertEqual((archive/'PROOF_NOTE.md').read_bytes(),self.proof)
        files=publish.snapshot(self.folder.parent,['speedtest_work'])
        publish.validate_paths(out,'speedtest',self.target.parent,files)
        cq.package_speed_note(self.item)
        self.log.assert_called_once()

    def test_unrelated_paths_stay_invalid(self):
        self.main.write_text('No link to an appendix')
        cq.package_speed_note(self.item)
        self.assertEqual(self.raw,self.response.read_bytes())
        with self.assertRaisesRegex(ValueError,'invalid proof_note_path'):
            publish.validate_paths(self.obj,'speedtest',self.target.parent,
                                   publish.snapshot(self.folder.parent,['speedtest_work']))
        self.log.assert_not_called()

    def test_wrong_scope_or_role(self):
        for change in (dict(role='prove'),dict(writable=[]),dict(project='x')):
            cq.package_speed_note({**self.item,**change})
            self.assertEqual(self.raw,self.response.read_bytes())
            self.log.assert_not_called()
