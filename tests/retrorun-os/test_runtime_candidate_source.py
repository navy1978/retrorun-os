import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('runtime_source_check',ROOT/'tools/check-retrorun-runtime-source.py')
check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check)

class RuntimeCandidateSourceTests(unittest.TestCase):
    def test_all_os_changes_must_survive_candidate_build(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);source=root/'candidate';reference=root/'prepared-os'
            for path in (source,reference):(path/'src/video').mkdir(parents=True)
            (source/'src/video/video.cpp').write_text('legacy viewport')
            (reference/'src/video/video.cpp').write_text('corrected OS landscape viewport')
            self.assertEqual(check.differences(source,reference),['src/video/video.cpp'])
            (source/'src/video/video.cpp').write_text('corrected OS landscape viewport')
            self.assertEqual(check.differences(source,reference),[])
            (source/'src/context.h').write_text('new unreviewed difference')
            self.assertEqual(check.differences(source,reference),['src/context.h'])
            (source/'src/main.cpp.orig').write_text('patch backup, not a compiled input')
            (reference/'src/context.h').write_text('new unreviewed difference')
            self.assertEqual(check.differences(source,reference),[])
