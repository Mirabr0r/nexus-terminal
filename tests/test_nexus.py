import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
import config
from utils.graphs import draw_graph, graph_panel
from utils.process_view import filter_rows
from modules.processes import collect_processes

class Tests(unittest.TestCase):
    def test_graph_dimensions(self):
        for w in (1, 20, 60):
            for h in (1, 3, 6):
                self.assertEqual([len(r) for r in draw_graph([0, 10, 100], w, h, 100)], [w]*h)
    def test_empty_graph(self):
        self.assertEqual(draw_graph([], 3, 2), ['   ', '   '])
    def test_panel(self):
        self.assertEqual([len(r) for r in graph_panel('CPU', [20], 20, 50, 3, str, 100)], [50]*5)
    def test_search_sort(self):
        rows=[dict(pid=1,name='Node',cpu=4,memory=7),dict(pid=2,name='Python',cpu=8,memory=2)]
        self.assertEqual(filter_rows(rows,'NODE','cpu')[0]['pid'],1)
        self.assertEqual(filter_rows(rows,'','cpu')[0]['pid'],2)
        self.assertEqual(filter_rows(rows,'','memory')[0]['pid'],1)
        self.assertEqual(filter_rows(rows,'2','name')[0]['pid'],2)
    def test_settings(self):
        with TemporaryDirectory() as tmp, patch.object(config,'SETTINGS_FILE',Path(tmp)/'settings.json'):
            config.SETTINGS_FILE.write_text('{"theme":"invalid","windows_refresh":42}')
            self.assertEqual(config.load_settings(),config.DEFAULT_SETTINGS)
            config.save_settings()
            self.assertEqual(config.load_settings(),config.settings)
    def test_linux_processes(self):
        import os
        self.assertTrue(any(r['pid']==os.getpid() for r in collect_processes()))

if __name__=='__main__': unittest.main()
