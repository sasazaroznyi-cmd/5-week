from typing import List, Optional, Dict
from datetime import date
from models import Transaction

class FinanceService:
    def __init__(self, transactions: Optional[List[Transaction]] = None):
        self._transactions = transactions if transactions is not None else []

    def add_transaction(self, ttype: str, amount: float, category: str, dt: date,
                        comment: Optional[str] = None) -> Transaction:
        if not self._transactions:
            new_id = 1
        else:
            new_id = max(t.id for t in self._transactions) + 1
        transaction = Transaction(
            id=new_id,
            type=ttype,
            amount=amount,
            category=category,
            date=dt,
            comment=comment
        )
        self._transactions.append(transaction)
        return transaction

    def get_all(self) -> List[Transaction]:
        return self._transactions.copy()

    def filter_by_category(self, category: str) -> List[Transaction]:
        return [transaction for transaction in self._transactions if transaction.category == category]

    def filter_by_date_range(self, start_date: date, end_date: date) -> List[Transaction]:
        return [t for t in self._transactions if start_date <= t.date <= end_date]

    def filter_by_keyword(self, keyword: str) -> List[Transaction]:
        keyword_lower = keyword.lower()
        return [t for t in self._transactions
                if keyword_lower in t.category.lower()
                or (t.comment and keyword_lower in t.comment.lower())]

    def delete_transaction(self, t_id: int) -> bool:
        for i, t in enumerate(self._transactions):
            if t.id == t_id:
                del self._transactions[i]
                return True
        return False

    def get_statistics(self) -> Dict:
        total_income = sum(t.amount for t in self._transactions if t.type == 'income')
        total_expense = sum(t.amount for t in self._transactions if t.type == 'expense')
        balance = total_income - total_expense
        categories = {}
        for t in self._transactions:
            categories[t.category] = categories.get(t.category, 0) + (t.amount if t.type == 'income' else -t.amount)
        return {
            'total_income': total_income,
            'total_expense': total_expense,
            'balance': balance,
            'by_category': categories
        }

    def get_monthly_stats(self, year: int, month: int) -> Dict:
        filtered = [t for t in self._transactions if t.date.year == year and t.date.month == month]
        income = sum(t.amount for t in filtered if t.type == 'income')
        expense = sum(t.amount for t in filtered if t.type == 'expense')
        return {'income': income, 'expense': expense, 'balance': income - expense}

    def filter_generator(self, category: Optional[str] = None, start_date: Optional[date] = None, end_date: Optional[date] = None):
        for t in self._transactions:
            if category and t.category != category:
                continue
            if start_date and t.date < start_date:
                continue
            if end_date and t.date > end_date:
                continue
            yield t