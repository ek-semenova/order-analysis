"""
Точка входа проекта. Запуск: python run.py
"""

import logging

import pandas as pd

import config
from src.analyzer import OrderAnalyzer


def setup_logging():
    """Пишем логи и в файл logs/errors.log, и в консоль."""
    config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(config.LOGS_DIR / config.LOG_FILENAME, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def save_report(results):
    """Сохраняет метрики по всем успешно обработанным файлам в один CSV."""
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = config.REPORTS_DIR / config.REPORT_FILENAME
    columns = ["source_file", "orders_count", "revenue", "avg_check"]
    pd.DataFrame(results, columns=columns).to_csv(report_path, index=False)
    return report_path


def main():
    setup_logging()

    analyzer = OrderAnalyzer(
        data_dir=config.DATA_DIR,
        status_column=config.STATUS_COLUMN,
        status_value=config.STATUS_VALUE,
        amount_column=config.AMOUNT_COLUMN,
        required_columns=config.REQUIRED_COLUMNS,
    )

    results, success, errors = analyzer.process_all()
    report_path = save_report(results)

    print(f"Обработано успешно: {success}, с ошибками: {errors}")
    print(f"Отчёт сохранён: {report_path}")


if __name__ == "__main__":
    main()
