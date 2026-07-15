import unittest
from datetime import date
from services import FinanceService
from models import Transaction

class TestFinanceService(unittest.TestCase):
    def setUp(self):
        self.service = FinanceService()
        self.t1 = self.service.add_transaction("income", 1000, "salary", date(2025, 1, 15))
        self.t2 = self.service.add_transaction("expense", 200, "food", date(2025, 1, 16), "lunch")
        self.t3 = self.service.add_transaction("expense", 300, "transport", date(2025, 2, 1))

    def test_add_transaction(self):
        self.assertEqual(len(self.service.get_all()), 3)
        self.assertEqual(self.t1.type, "income")
        self.assertEqual(self.t1.amount, 1000)

    def test_delete_transaction(self):
        self.assertTrue(self.service.delete_transaction(self.t2.id))
        self.assertEqual(len(self.service.get_all()), 2)
        self.assertIsNone(self.service.delete_transaction(999))

    def test_filter_by_category(self):
        result = self.service.filter_by_category("food")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].id, self.t2.id)

    def test_filter_by_date_range(self):
        start = date(2025, 1, 1)
        end = date(2025, 1, 31)
        result = self.service.filter_by_date_range(start, end)
        self.assertEqual(len(result), 2)
        self.assertIn(self.t1, result)
        self.assertIn(self.t2, result)

    def test_filter_by_keyword(self):
        result = self.service.filter_by_keyword("lunch")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].id, self.t2.id)

    def test_statistics(self):
        stats = self.service.get_statistics()
        self.assertEqual(stats['total_income'], 1000)
        self.assertEqual(stats['total_expense'], 500)
        self.assertEqual(stats['balance'], 500)
        self.assertEqual(stats['by_category']['salary'], 1000)
        self.assertEqual(stats['by_category']['food'], -200)
        self.assertEqual(stats['by_category']['transport'], -300)

    def test_monthly_stats(self):
        stats = self.service.get_monthly_stats(2025, 1)
        self.assertEqual(stats['income'], 1000)
        self.assertEqual(stats['expense'], 200)
        self.assertEqual(stats['balance'], 800)

    def test_delete_non_existent(self):
        self.assertFalse(self.service.delete_transaction(999))

    def test_add_transaction_auto_id(self):
        t4 = self.service.add_transaction("expense", 50, "entertainment", date(2025, 2, 2))
        self.assertEqual(t4.id, 4)

    def test_get_all_returns_copy(self):
        all_books = self.service.get_all()
        self.assertEqual(len(all_books), 3)
        all_books.append(None)  # изменение копии не влияет на оригинал
        self.assertEqual(len(self.service.get_all()), 3)

    def test_filter_by_category_no_match(self):
        result = self.service.filter_by_category("notexists")
        self.assertEqual(len(result), 0)

    def test_filter_generator(self):
        gen = self.service.filter_generator(category="food")
        self.assertEqual(next(gen).id, self.t2.id)
        with self.assertRaises(StopIteration):
            next(gen)

if __name__ == "__main__":
    unittest.main()