import argparse
import logging
import sys
from pathlib import Path
from datetime import datetime

from storage import load_transactions, save_transactions, export_to_csv
from services import FinanceService
from validators import validate_type, validate_amount, validate_category, validate_date
from report import top_categories

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "app.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

def setup_parser():
    parser = argparse.ArgumentParser(description="CLI-трекер расходов и доходов")
    subparsers = parser.add_subparsers(dest="command", required=True, help="Команды")

    add_parser = subparsers.add_parser("add", help="Добавить транзакцию")
    add_parser.add_argument("type", choices=["income", "expense"], help="Тип: income или expense")
    add_parser.add_argument("amount", type=float, help="Сумма")
    add_parser.add_argument("category", help="Категория")
    add_parser.add_argument("date", help="Дата в формате YYYY-MM-DD")
    add_parser.add_argument("-c", "--comment", help="Комментарий")

    list_parser = subparsers.add_parser("list", help="Показать транзакции")
    list_parser.add_argument("--category", help="Фильтр по категории")
    list_parser.add_argument("--start-date", help="Начальная дата (YYYY-MM-DD)")
    list_parser.add_argument("--end-date", help="Конечная дата (YYYY-MM-DD)")
    list_parser.add_argument("--keyword", help="Поиск по категории или комментарию")

    stats_parser = subparsers.add_parser("stats", help="Показать статистику")
    stats_parser.add_argument("--month", help="Месяц в формате YYYY-MM", required=False)

    top_parser = subparsers.add_parser("top", help="Топ категорий по расходам")
    top_parser.add_argument("--n", type=int, default=3, help="Количество категорий")

    delete_parser = subparsers.add_parser("delete", help="Удалить транзакцию по ID")
    delete_parser.add_argument("id", type=int, help="ID транзакции")

    export_parser = subparsers.add_parser("export", help="Экспорт в CSV")
    export_parser.add_argument("output", help="Путь к выходному CSV-файлу")

    import_parser = subparsers.add_parser("import", help="Импорт из CSV")
    import_parser.add_argument("input", help="Путь к CSV-файлу")

    return parser
def display_transactions(transactions, title="Транзакции"):
    if not transactions:
        print("Нет транзакций.")
        return
    print(f"\n--- {title} ---")
    for t in transactions:
        sign = "+" if t.type == "income" else "-"
        print(f"{t.id:3}. {t.date} {sign}{t.amount:8.2f}  {t.category}  {t.comment or ''}")

def main():
    parser = setup_parser()
    args = parser.parse_args()

    transactions = load_transactions()
    service = FinanceService(transactions)

    logging.info(f"Команда: {args.command}")

    try:
        if args.command == "add":
            if not (validate_type(args.type) and validate_amount(args.amount) and validate_category(args.category) and validate_date(args.date)):
                print("Ошибка валидации данных.")
                sys.exit(1)
            dt = datetime.strptime(args.date, "%Y-%m-%d").date()
            t = service.add_transaction(args.type, args.amount, args.category, dt, args.comment)
            save_transactions(service.get_all())
            print(f"Транзакция добавлена (ID: {t.id})")
            logging.info(f"Добавлена транзакция {t.id}")

        elif args.command == "list":
            result = service.get_all()
            if args.category:
                result = service.filter_by_category(args.category)
            if args.start_date and args.end_date:
                start = datetime.strptime(args.start_date, "%Y-%m-%d").date()
                end = datetime.strptime(args.end_date, "%Y-%m-%d").date()
                result = service.filter_by_date_range(start, end)
            if args.keyword:
                result = service.filter_by_keyword(args.keyword)
            display_transactions(result)

        elif args.command == "stats":
            if args.month:
                year, month = map(int, args.month.split('-'))
                stats = service.get_monthly_stats(year, month)
                print(f"Статистика за {args.month}:")
                print(f"  Доходы: {stats['income']:.2f}")
                print(f"  Расходы: {stats['expense']:.2f}")
                print(f"  Баланс: {stats['balance']:.2f}")
            else:
                stats = service.get_statistics()
                print("\n--- Общая статистика ---")
                print(f"Всего доходов: {stats['total_income']:.2f}")
                print(f"Всего расходов: {stats['total_expense']:.2f}")
                print(f"Баланс: {stats['balance']:.2f}")
                print("По категориям:")
                for cat, amt in stats['by_category'].items():
                    print(f"  {cat}: {amt:.2f}")

        elif args.command == "top":
            top = top_categories(service, args.n)
            print(f"\nТоп-{args.n} категорий по расходам:")
            for cat, amt in top:
                print(f"  {cat}: {amt:.2f}")

        elif args.command == "delete":
            if service.delete_transaction(args.id):
                save_transactions(service.get_all())
                print(f"Транзакция {args.id} удалена.")
                logging.info(f"Удалена транзакция {args.id}")
            else:
                print(f"Транзакция с ID {args.id} не найдена.")

        elif args.command == "export":
            export_to_csv(service.get_all(), args.output)
            print(f"Экспорт завершён: {args.output}")
            logging.info(f"Экспорт в {args.output}")

        elif args.command == "import":
            import csv
            from pathlib import Path
            input_path = Path(args.input)
            if not input_path.exists():
                print(f"Файл {args.input} не найден.")
                sys.exit(1)
            with open(input_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        ttype = row['type']
                        amount = float(row['amount'])
                        category = row['category']
                        dt = datetime.strptime(row['date'], "%Y-%m-%d").date()
                        comment = row.get('comment')
                        if validate_type(ttype) and validate_amount(amount) and validate_category(category):
                            service.add_transaction(ttype, amount, category, dt, comment)
                    except (KeyError, ValueError):
                        logging.warning(f"Пропущена строка: {row}")
            save_transactions(service.get_all())
            print("Импорт завершён.")

        else:
            parser.print_help()

    except Exception as e:
        logging.error(f"Ошибка: {e}")
        print(f"Произошла ошибка. Подробности в logs/app.log")
        sys.exit(1)

if __name__ == "__main__":
    main()