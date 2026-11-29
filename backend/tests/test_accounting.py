import unittest

from app.accounting import balanced_entries
from app.common import Problem


class PostingTest(unittest.TestCase):
    def test_split_sale_and_repayment(self):
        sale = balanced_entries("sale", 50000, 20000, 20000, 10000, "ramesh")
        self.assertEqual([(line.account, line.side, line.amount) for line in sale], [
            ("CASH", "debit", 20000), ("UPI_RECORDED", "debit", 20000),
            ("CUSTOMER_RECEIVABLE", "debit", 10000), ("SALES_REVENUE", "credit", 50000),
        ])
        repayment = balanced_entries("repayment", 5000, 5000, 0, 0, "ramesh")
        self.assertEqual({line.account for line in repayment}, {"CASH", "CUSTOMER_RECEIVABLE"})
        self.assertEqual(repayment[-1].side, "credit")

    def test_expense_is_balanced(self):
        lines = balanced_entries("expense", 1500, 1000, 500, 0, None)
        self.assertEqual(sum(line.amount for line in lines if line.side == "credit"), 1500)
        self.assertEqual(sum(line.amount for line in lines if line.side == "debit"), 1500)

    def test_invalid_money_and_allocations(self):
        for args in [(0, 0, 0, 0), (100, -1, 101, 0), (100, 0, 99, 0), (100.0, 100, 0, 0),
                     (True, 1, 0, 0), (10**12 + 1, 10**12 + 1, 0, 0), (100, 0, 0, 100)]:
            with self.subTest(args=args), self.assertRaises(Problem):
                balanced_entries("sale", *args, None)
