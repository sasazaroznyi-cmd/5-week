from dataclasses import dataclass
from typing import Optional
from datetime import date

@dataclass
class Transaction:
    id: int
    type: str
    amount: float
    category: str
    date: date
    comment: Optional[str] = None

    def __post_init__(self):
        if self.type not in ('income', 'expense'):
            raise ValueError("Тип должен быть 'income' или 'expense'")
        if self.amount <= 0:
            raise ValueError("Сумма должна быть положительной")
        if not self.category or not self.category.strip():
            raise ValueError("Категория не может быть пустой")
        if not isinstance(self.date, date):
            raise ValueError("Дата должна быть объектом date")
