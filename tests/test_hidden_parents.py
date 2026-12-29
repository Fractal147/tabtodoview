import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path


class HiddenParentTest(unittest.TestCase):
    def test_only_visible_parents_contribute_indentation(self):
        script = Path(__file__).resolve().parents[1] / 'TABTODOVIEW.py'
        today = date.today().isoformat()
        tasks = (
            'Unrelated\n'
            '\tOrdinary child\n'
            'x Finished\n'
            '\tx Also finished\n'
            '\t\tOpen task due:' + today + '\n'
            '\t\t\tVisible child\n'
            'Another task\n'
            '\tx Finished branch\n'
            '\t\tStill open\n'
        )
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / 'todo.txt'
            source.write_text(tasks, encoding='utf-8')
            subprocess.run([sys.executable, str(script), str(source)], check=True,
                           stdout=subprocess.DEVNULL)
            output = Path(str(source) + '_ttv').read_text(encoding='utf-8')
            self.assertEqual(source.read_text(encoding='utf-8'), tasks)

        self.assertNotIn('Finished', output)
        self.assertIn('1 Unrelated\n2 \tOrdinary child\n5 Open task', output)
        self.assertIn('7 Another task\n9 \tStill open\n', output)
        # The task appears in both due-date views and the full list.
        self.assertEqual(output.count('5 Open task due:' + today + '\n6 \tVisible child'), 3)
