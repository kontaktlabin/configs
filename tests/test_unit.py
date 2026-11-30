import os

# Since src/configs.py is now in src, we import it. 
# We need to make sure the path is correct.
import sys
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

if __name__ == '__main__':
    unittest.main()