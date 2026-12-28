import unittest
from check_receipt import exchanged


class ReceiptTest(unittest.TestCase):
    before = [[1, 2, 3], [1, 4, 5]]

    def test_retained_starter(self):
        self.assertTrue(exchanged(self.before, [[1, 4, 3], [1, 2, 5]], 1))

    def test_no_op(self):
        self.assertFalse(exchanged(self.before, self.before, 1))

    def test_missing_peer(self):
        self.assertFalse(exchanged(self.before, [[1, 4, 3]], 1))

    def test_one_sided(self):
        self.assertFalse(exchanged(self.before, [[1, 4, 3], [1, 4, 5]], 1))

    def test_wrong_slot(self):
        self.assertFalse(exchanged(self.before, [[1, 2, 5], [1, 4, 3]], 1))

    def test_received_in_wrong_position(self):
        self.assertFalse(exchanged(self.before, [[1, 3, 4], [1, 2, 5]], 1))

    def test_retained_members_swapped(self):
        self.assertFalse(exchanged(self.before, [[3, 4, 1], [1, 2, 5]], 1))
