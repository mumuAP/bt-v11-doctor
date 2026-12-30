import unittest
from bt_v11_doctor import catalogs, rules, sdk


class SDK(unittest.TestCase):
    def test_index(self):
        self.assertEqual(sdk.API["sub.balances.get"], {"address": True, "block": False})
        self.assertIn("coldkey_ss58", sdk.API["sub.balances.balance"])
        self.assertIn("fee", [k.split(".")[-1] for k in sdk.API if "ExtrinsicResult." in k])

    def test_evidence(self):
        index = catalogs.load()[0]
        pairs = [(n, k) for k, n in rules.SYMBOLS.items()]
        for number, entries in [(12, rules.MG), (14, rules.READS), (14, rules.WRITES), *rules.ADVICE.items()]:
            pairs.extend((number, k) for k in entries)
        for number, key in pairs:
            check = rules.advice(number, key, index)["check"]
            if check["status"] == "verified" or check["sdk"]["status"] == "verified":
                self.assertIn(check["sdk"]["path"], sdk.API)
        self.assertEqual(rules.lookup("add_stake", index)["check"]["sdk"]["status"], "unknown")
        self.assertEqual(rules.lookup("get_balance", index)["check"]["sdk"]["status"], "verified")
