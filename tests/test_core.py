import unittest, tempfile, sqlite3, hashlib
from contextlib import closing
from pathlib import Path
from pipeline import SOURCE,build,OUTPUT
from dashboard import query,scenario,valuation
from analytics import annual_irr,dcf
class Core(unittest.TestCase):
    def test_database_integrity(self):
        with closing(sqlite3.connect(OUTPUT/'fin360.sqlite')) as con:self.assertEqual(con.execute('PRAGMA integrity_check').fetchone()[0],'ok')
    def test_all_scenarios(self):
        for s in ['Bear','Base','Bull']:
            a=scenario(s);self.assertAlmostEqual(valuation(s)['value_per_share'],a['sotp_price'],places=6)
    def test_corrected_lbo(self):self.assertAlmostEqual(scenario('Base')['irr'],0.14273630113271496,places=9)
    def test_mc(self):
        r=query('SELECT * FROM risk_summary')[0];self.assertEqual(r['runs'],10000);self.assertAlmostEqual(r['median'],2244.7842374987968,places=6)
    def test_validation(self):self.assertEqual(query("SELECT COUNT(*) AS n FROM validation WHERE status!='PASS'")[0]['n'],0)
    def test_input_hash(self):self.assertEqual(query('SELECT sha256 FROM metadata')[0]['sha256'],hashlib.sha256(SOURCE.read_bytes()).hexdigest())
    def test_invalid_terminal(self):
        with self.assertRaises(ValueError):dcf([1],[1],1,.04,.05,.20,0,1)
    def test_irr(self):self.assertAlmostEqual(annual_irr([-100,0,110]),.1,places=8)
    def test_sensitivity(self):self.assertGreater(valuation('Base',.13)['value_per_share'],valuation('Base',.17)['value_per_share'])
    def test_no_missing_forecast_keys(self):self.assertEqual(len(query('SELECT * FROM financials')),20)
    def test_fresh_rebuild(self):
        with tempfile.TemporaryDirectory() as p:
            m=build(SOURCE,Path(p));self.assertEqual(m['failures'],0);self.assertEqual(m['checks'],227)
            self.assertAlmostEqual(scenario('Base',Path(p)/'fin360.sqlite')['sotp_price'],scenario('Base')['sotp_price'],places=8)
if __name__=='__main__':unittest.main()
