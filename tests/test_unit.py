import os

# Since src/configs.py is now in src, we import it. 
# We need to make sure the path is correct.
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src import configs


class TestLogic(unittest.TestCase):

    def test_expand_paths(self):
        # Test $HOME expansion
        dest = "$HOME/test.txt"
        
        # Mock Path.home() if necessary, but testing with actual home is usually okay in a controlled env
        # For better isolation, we'll mock Path.home
        with patch('pathlib.Path.home', return_value=Path('/home/user')):
            abs_dest, _ = configs.expand_paths(dest)
            self.assertEqual(abs_dest, Path('/home/user/test.txt'))
    
    def test_serialize_paths(self):
        home = "/home/user"
        configs_dir = "/configs/repo"
        
        with patch('pathlib.Path.home', return_value=Path(home)), \
             patch('src.configs.CONFIGS_DIR', Path(configs_dir)):
            abs_dest = Path(f"{home}/myfile.txt")
            abs_src = Path(f"{configs_dir}/hosts/test/myfile.txt")
            
            raw_dest, raw_src = configs.serialize_paths(abs_dest, abs_src)
            
            self.assertEqual(raw_dest, "$HOME/myfile.txt")
            self.assertEqual(raw_src, "$CONFIGS_DIR/hosts/test/myfile.txt")

    def test_get_repo_src(self):
        host_name = "test-machine"
        abs_dest = Path("/home/user/.bashrc")
        
        # Mock CONFIGS_DIR
        with patch('src.configs.CONFIGS_DIR', Path("/configs/repo")):
            repo_src = configs.get_repo_src(abs_dest, host_name)
            # Expected: /configs/repo/hosts/test-machine/home/user/.bashrc
            self.assertEqual(repo_src, Path("/configs/repo/hosts/test-machine/home/user/.bashrc"))

    def test_get_repo_src_invalid(self):
        host_name = "test-machine"
        # Test with something not under /
        abs_dest = Path("relative/path")
        
        with patch('src.configs.CONFIGS_DIR', Path("/configs/repo")):
            repo_src = configs.get_repo_src(abs_dest, host_name)
            self.assertIsNone(repo_src)

    def test_host_name_for_map(self):
        # Profile layout path yields the profile name
        map_file = Path("/configs/repo/hosts/hm-lt-legion-pc-001/configs_map.cfg")
        self.assertEqual(configs.host_name_for_map(map_file), "hm-lt-legion-pc-001")

        # Non-standard path falls back to the local hostname
        with patch.dict(os.environ, {"TEST_HOSTNAME": "fallback-host"}):
            self.assertEqual(configs.host_name_for_map(Path("/tmp/other/map.cfg")), "fallback-host")
            self.assertEqual(configs.host_name_for_map(Path("/hosts/configs_map.cfg")), "fallback-host")

    def test_seed_host_profile_mappings_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            src_dir = base / "hosts" / "source-host"
            src_dir.mkdir(parents=True)
            (src_dir / "configs_map.cfg").write_text(
                "[mappings]\n$HOME/.bashrc = 0o644,labin,labin\n\n[mkarch.packages]\nextra = vim\n"
            )
            mirror_file = src_dir / "home" / "labin" / ".bashrc"
            mirror_file.parent.mkdir(parents=True)
            mirror_file.write_text("mirror content")

            with patch('src.configs.CONFIGS_DIR', base):
                configs.seed_host_profile("source-host", "target-host")

            dst_map = base / "hosts" / "target-host" / "configs_map.cfg"
            self.assertTrue(dst_map.exists())
            seeded = configs.load_maps(dst_map)
            self.assertEqual(seeded.get("mappings", "$HOME/.bashrc"), "0o644,labin,labin")
            self.assertFalse(seeded.has_section("mkarch.packages"))
            # Mirror tree layout is preserved
            self.assertEqual((base / "hosts/target-host/home/labin/.bashrc").read_text(), "mirror content")

    def test_seed_host_profile_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            src_dir = base / "hosts" / "source-host"
            src_dir.mkdir(parents=True)
            (src_dir / "configs_map.cfg").write_text("[mappings]\n$HOME/.bashrc = 0o644,labin,labin\n")

            with patch('src.configs.CONFIGS_DIR', base):
                configs.seed_host_profile("source-host", "target-host")
                first = (base / "hosts/target-host/configs_map.cfg").read_text()
                configs.seed_host_profile("source-host", "target-host")
                second = (base / "hosts/target-host/configs_map.cfg").read_text()

            self.assertEqual(first, second)

if __name__ == '__main__':
    unittest.main()