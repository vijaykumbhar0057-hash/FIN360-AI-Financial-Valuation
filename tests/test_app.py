"""Optional UI smoke test; runs when Streamlit is installed."""
import unittest,importlib.util
from pathlib import Path
@unittest.skipUnless(importlib.util.find_spec('streamlit'),'Streamlit dependency unavailable')
class App(unittest.TestCase):
    def test_pages(self):
        from streamlit.testing.v1 import AppTest
        a=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=60).run()
        self.assertEqual(len(a.exception),0)
        for page in ['Financial statements','Valuation lab','Monte Carlo risk','M&A advisory','LBO & covenants','Data quality & sources']:
            a.sidebar.radio[0].set_value(page).run();self.assertEqual(len(a.exception),0,page)
        a.sidebar.selectbox[0].set_value('Bull').run();self.assertEqual(len(a.exception),0)
