"""Self-authored synthetic labels, scored per snippet and rule."""
import unittest
from bt_v11_doctor.scan import python_hits

CASES = [
    ("sub.set_commitment(x)", 32), ("sub.compose_call(x)", 33),
    ("self.subtensor.sign_and_send_extrinsic(x)", 33),
    ("import bittensor.core.extrinsics", 34), ("from bittensor.core import foo", 34),
    ("mg.uids", 35), ("self.metagraph.validator_permit", 35),
    ("def run(conn: bt.Subtensor):\n a=conn\n b=a\n b.get_balance(x)", 14),
    ("s=self.subtensor\ns.get_all_commitments(1)", 14),
    ("x=mg\nx.S", 12), ("graph = mg\ngraph.R", 35),
    ("sub.get_root_claim_type(a)", 36), ("sub.remove_liquidity()", 36),
    ("sub.set_delegate_take()", 14), ("bt.Axon()", 1), ("bt.logging.info(x)", 11),
    ("db.compose_call()", 0), ("bt.calls.Commitments.set_commitment()", 0),
    ("class Queue:\n def compose_call(self): pass", 0), ("client.submit_call(x)", 0),
    ("mg.hotkeys", 0), ("mg.validators", 0), ("mg.num_uids", 0),
    ("from app.core import model", 0), ("sub.balances.get(x)", 0),
    ("'mg.uids'", 0), ("# sub.sign_and_send_extrinsic()", 0),
    ("def run(conn: DB):\n conn.get_balance(a)", 0),
    ("db.uids", 0), ("bt.http_auth.sign(x)", 0),
    ("sub.subnets.metagraph(1)", 0), ("logging.info(x)", 0),
]


def score():
    tp = fp = fn = 0
    for source, label in CASES:
        observed = set()
        python_hits(source, lambda n, *_: observed.add(n))
        expected = {label} if label else set()
        tp += len(observed & expected)
        fp += len(observed - expected)
        fn += len(expected - observed)
    return tp, fp, fn


class Labels(unittest.TestCase):
    def test_labels(self):
        self.assertEqual(score(), (16, 0, 0))
