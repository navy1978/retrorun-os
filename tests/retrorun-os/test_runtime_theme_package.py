"""Factory runtime must install the GO2 default and optional SDL artifacts and OS-only theme default."""
from pathlib import Path
import os,subprocess,tempfile,unittest
ROOT=Path(__file__).resolve().parents[2]
RECIPE=ROOT/'distributions/RetroRunOS/packages/retrorun/package.mk'
class RuntimeThemePackageTests(unittest.TestCase):
    def test_pinned_feature_branch_and_sdl_recipe(self):
        script='source "$1"; printf "%s\\n%s\\n%s\\n" "$PKG_VERSION" "$PKG_GIT_CLONE_BRANCH" "$PKG_DEPENDS_TARGET"'
        pin,branch,deps=subprocess.check_output(['bash','-ec',script,'recipe',str(RECIPE)],text=True).splitlines()
        self.assertRegex(pin,r'^[0-9a-f]{40}$')
        self.assertEqual(branch,'fix/n64-threaded-input')
        expected_patches = {
            '010-tate-arcade-orientation.patch',
            '011-launcher-palettes.patch',
            '012-contentless-cores.patch',
            '013-logical-screenshot-rotation.patch',
            '014-stock-pcsx-file-io.patch',
            '015-arm64-core-simd-boundary.patch',
            '016-screenshot-aspect-effects.patch',
            '017-black-white-theme.patch',
            '018-retro-run-os-game-input-and-arc-video.patch',
            '019-arc-megadrive-controller-selection.patch',
            '020-arc-megadrive-ab-and-rumble.patch',
            '021-fe-confirm-quit-on-root-back.patch',
            '022-arc-flycast-minimum-rumble-pulse.patch',
            '023-arc-recover-disconnected-go2-audio.patch',
            '024-fe-confirm-resume-on-root-back.patch',
            '025-fe-align-menu-buttons.patch',
            '026-fe-orient-bezels-for-native-panel.patch',
        }
        self.assertEqual({p.name for p in (RECIPE.parent/'patches').glob('*.patch')}, expected_patches)
        self.assertIn('SDL2',deps.split());self.assertIn('openal-soft',deps.split());self.assertIn('libevdev',deps.split())
        self.assertIn('PLATFORM=linux-sdl2',RECIPE.read_text());self.assertIn('PLATFORM=linux-go2',RECIPE.read_text())
    def test_installs_sdl_under_standard_runtime_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/'source';install=root/'image';source.mkdir()
            (source/'retrorun-sdl2').write_bytes(b'approved SDL fixture');(source/'retrorun').write_bytes(b'approved GO2 fixture')
            (source/'src').mkdir();(source/'src/globals.cpp').write_text('std::string release = "3.2.4";\n')
            (source/'deps/minizip').mkdir(parents=True);(source/'deps/minizip/LICENSE').write_text('license fixture')
            subprocess.run(['bash','-ec','source "$1"; makeinstall_target','recipe',str(RECIPE)],cwd=source,env=dict(os.environ,INSTALL=str(install),PKG_BUILD=str(source)),check=True)
            self.assertEqual((install/'usr/bin/retrorun').read_bytes(),b'approved GO2 fixture')
            self.assertTrue((install/'usr/bin/retrorun').is_symlink())
            self.assertEqual((install/'usr/bin/retrorun-sdl2').read_bytes(),b'approved SDL fixture')
            self.assertIn('GO2 default + SDL2, OSD themes',(install/'usr/share/retrorun-os/retrorun-version').read_text())

    def test_factory_defaults_native_backend_and_performance_catalog(self):
        config=(ROOT/'distributions/RetroRunOS/packages/retrorun-system/sources/retrorun.cfg').read_text()
        self.assertIn('retrorun_runtime_backend = go2',config)
        self.assertIn('retrorun_flycast_game_profile = best_performance',config)
