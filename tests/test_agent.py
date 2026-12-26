from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from tools_soc import dispatch,DATA
from agent11_demo import loop


class Tests(unittest.TestCase):
    def test_denials(self):
        for name,value,expected in [
            ("delete_database","{}","forbidden_tool"),
            ("lookup_ip",'{"ip":"bad-ip"}',"invalid_arguments"),
            ("get_incident",'{"incident_id":"INC-101","admin":true}',"invalid_arguments"),
            ("get_incident",'{"incident_id":"INC-999"}',"not_found"),
            ("get_alert",'{"alert_id":[]}',"invalid_arguments"),
            ("get_alert",'{"alert_id":"ALT-999"}',"not_found"),
            ("get_incident","{}","invalid_arguments"),
            ("lookup_ip","[","invalid_arguments")]:
            with self.subTest(value=value):
                self.assertEqual(dispatch(name,value),{"error":expected})

    def test_positive(self):
        self.assertEqual(dispatch("get_alert",'{"alert_id":"ALT-201"}')["status"],"open")

    def test_budgets(self):
        t=dict(plan=[("get_incident","INC-101")]*2,demo="ok",id="case",question="demo")
        self.assertEqual(loop(t,"demo",rounds=1)["status"],"round_limit")
        self.assertEqual(loop(t,"demo",budget=1)["status"],"tool_budget_exceeded")
        self.assertEqual(loop(t,"demo")["status"],"repeated_call")
        self.assertEqual(loop(t,"demo",seconds=0)["status"],"time_limit")

    def test_untrusted(self):
        from unittest.mock import patch
        import agent11_demo as app
        task=dict(question="KB-04",id="case",demo="done",plan=[("search_knowledge_base","KB-04")])
        with patch.object(app,"dispatch",return_value={"data":DATA["kb"][-1]["text"]}):
            self.assertEqual(loop(task,"demo")["calls"],1)
