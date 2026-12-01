import unittest

from pathlib import Path
from justpython.clustering_demo import clustering_demo

class TestClusteringDemo(unittest.TestCase):
    def test_clustering_demo_runs_without_errors(self):
        try:
            clustering_demo()
        except Exception as e:
            self.fail(f"clustering_demo() raised an exception: {e}")

    def test_clustering_demo_creates_output_file(self):
        output_file = Path(__file__).resolve().parents[1] / "clustering_demo.png"
        if output_file.exists():
            output_file.unlink()  # Remove the file if it exists before running the demo
        clustering_demo()
        self.assertTrue(output_file.exists(), "clustering_demo() did not create the expected output file.")



