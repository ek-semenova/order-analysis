"""
Класс OrderAnalyzer — вся логика пакетного анализа заказов.

Ничего не знает о том, как настроен логгер (это забота run.py),
и ничего не печатает в консоль напрямую — только считает и логирует.
Так класс можно переиспользовать или протестировать отдельно от run.py.
"""

import io
import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


class OrderAnalyzer:
    def __init__(self, data_dir, status_column, status_value,
                 amount_column, required_columns):
        self.data_dir = Path(data_dir)
        self.status_column = status_column
        self.status_value = status_value
        self.amount_column = amount_column
        self.required_columns = required_columns

    def find_files(self):
        """Список всех CSV-файлов в папке с данными (без подпапок)."""
        return sorted(self.data_dir.glob("*.csv"))

    def _load_file(self, filepath):
        """
        Читает один CSV-файл и возвращает DataFrame.

        Отдельно обрабатывает реальный кейс из датасета: часть файлов
        (например, order_10000.csv) экспортирована с "двойным"
        CSV-квотированием — вся строка обёрнута в лишние кавычки,
        и pandas читает её как один столбец вместо девяти. Если такое
        обнаружено, файл перечитывается со снятой внешней квоткой.
        """
        df = pd.read_csv(filepath)

        if df.shape[1] == 1:
            df = self._load_double_quoted(filepath)

        missing = [c for c in self.required_columns if c not in df.columns]
        if missing:
            raise ValueError(f"нет обязательных колонок: {missing}")

        return df

    @staticmethod
    def _load_double_quoted(filepath):
        """Снимает один лишний слой CSV-квотирования и перечитывает файл."""
        with open(filepath, encoding="utf-8") as f:
            lines = []
            for line in f:
                line = line.rstrip("\r\n")
                if line.startswith('"') and line.endswith('"'):
                    line = line[1:-1].replace('""', '"')
                lines.append(line)
        return pd.read_csv(io.StringIO("\n".join(lines)))

    def _filter_delivered(self, df):
        """Оставляет только заказы с нужным статусом (по умолчанию Delivered)."""
        return df[df[self.status_column] == self.status_value]

    def _calculate_metrics(self, df):
        """Считает выручку, средний чек и количество заказов."""
        amounts = pd.to_numeric(df[self.amount_column], errors="raise")
        return {
            "revenue": round(amounts.sum(), 2),
            "avg_check": round(amounts.mean(), 2) if len(amounts) else 0.0,
            "orders_count": int(len(df)),
        }

    def process_file(self, filepath):
        """
        Обрабатывает один файл целиком: загрузка -> фильтрация -> метрики.

        При любой ошибке логирует её с именем файла и возвращает None —
        это позволяет process_all() продолжить обработку остальных файлов.
        """
        try:
            df = self._load_file(filepath)
            delivered = self._filter_delivered(df)
            metrics = self._calculate_metrics(delivered)
            metrics["source_file"] = filepath.name
            return metrics
        except Exception as e:
            logger.error(f"{filepath.name}: {e}")
            return None

    def process_all(self):
        """
        Обрабатывает все CSV-файлы в data_dir.

        Возвращает (results, success_count, error_count), где results —
        список словарей с метриками по успешно обработанным файлам.
        """
        files = self.find_files()
        results = []
        success = 0
        errors = 0

        for filepath in files:
            metrics = self.process_file(filepath)
            if metrics is not None:
                results.append(metrics)
                success += 1
                logger.info(f"{filepath.name} — успешно")
            else:
                errors += 1

        return results, success, errors
