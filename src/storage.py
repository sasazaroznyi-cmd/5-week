import json
import csv
import logging
from pathlib import Path
from datetime import datetime
from models import Transaction

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
TRANSACTIONS_FILE = DATA_DIR / "transactions.json"


def load_transactions() -> list[Transaction]:
    try:
        with open(TRANSACTIONS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            logging.warning("JSON-файл содержит некорректную структуру (ожидался список).")
            return []

        transactions = []
        for item in data:
            try:
                if not isinstance(item, dict):
                    logging.warning(f"Пропущена некорректная запись (ожидался словарь): {item}")
                    continue
                # Преобразование даты
                item["date"] = datetime.strptime(item['date'], "%Y-%m-%d").date()
                transactions.append(Transaction(**item))
            except (KeyError, ValueError, TypeError) as e:
                logging.warning(f"Пропущена повреждённая транзакция: {item}. Ошибка: {e}")
                continue
        return transactions
    except (FileNotFoundError, json.decoder.JSONDecodeError):
        return []


def save_transactions(transactions: list[Transaction]) -> None:
    with open(TRANSACTIONS_FILE, "w", encoding="utf-8") as f:
        json.dump([{
            'id': t.id,
            'type': t.type,
            'amount': t.amount,
            'category': t.category,
            'date': t.date.isoformat(),
            'comment': t.comment
        } for t in transactions], f, ensure_ascii=False, indent=2)


def export_to_csv(transactions: list[Transaction], filename: str) -> None:
    csv_path = Path(filename)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "type", "amount", "category", "date", "comment"])
        writer.writeheader()
        for t in transactions:
            writer.writerow({
                'id': t.id,
                'type': t.type,
                'amount': t.amount,
                'category': t.category,
                'date': t.date.isoformat(),
                'comment': t.comment
            })