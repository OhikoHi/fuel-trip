"""Чтение и разбор файла с чеками АЗС."""
import csv
import logging
from decimal import Decimal, InvalidOperation

from .volume import Volume

FIELDS_COUNT = 7
FUEL = "АИ-95"

logger = logging.getLogger(__name__)


def parse_number(text: str) -> Decimal:
    """Превращает число из чека в Decimal.

    Параметры:
        text — число как текст из файла: сумма «1 405,32» или пробег «84 312».
               Пробелы между разрядами убрать, запятую заменить точкой.
    Возвращает:
        Decimal: «1 405,32» -> Decimal('1405.32').
        Если текст не число, выбрасывает InvalidOperation.
    """
    cleaned = text.strip().replace(" ", "").replace("\u00a0", "").replace(",", ".")
    return Decimal(cleaned)


def read_receipts(path: str) -> list:
    """Читает файл с чеками.

    Возвращает list чеков по порядку пробега; чек — dict с ключами
    "date", "city", "region" (str), "odometer" (int, км),
    "liters" (Volume — через Volume.from_text), "cost" (Decimal, руб.).
    """
    receipts = []
    last_odometer = None

    with open(path, encoding="utf8") as f:
        reader = csv.reader(f, delimiter=";")
        for line_no, row in enumerate(reader, start=1):
            row = [field.strip() for field in row]

            # Пустые строки и комментарии
            if not row or not any(row) or row[0].startswith("#"):
                continue

            # Строка не из 7 полей
            if len(row) != FIELDS_COUNT:
                logger.warning(
                    "Строка %d: не из %d полей, пропущено: %r",
                    line_no, FIELDS_COUNT, row,
                )
                continue

            date, city, region, fuel, odometer_text, liters_text, cost_text = row

            # Не бензин (кофе и т.п.)
            if fuel != FUEL:
                logger.warning(
                    "Строка %d: не %s (%s), пропущено",
                    line_no, FUEL, fuel,
                )
                continue

            # Нечитаемые числа
            try:
                odometer = int(parse_number(odometer_text))
                liters = Volume.from_text(liters_text)
                cost = parse_number(cost_text)
            except (InvalidOperation, ValueError) as exc:
                logger.warning(
                    "Строка %d: нечитаемое число (%s), пропущено",
                    line_no, exc,
                )
                continue

            # Дубль или пробег не растёт
            if last_odometer is not None and odometer <= last_odometer:
                logger.warning(
                    "Строка %d: пробег %d не больше предыдущего %d (дубль), пропущено",
                    line_no, odometer, last_odometer,
                )
                continue

            last_odometer = odometer
            receipts.append({
                "date": date,
                "city": city,
                "region": region,
                "odometer": odometer,
                "liters": liters,
                "cost": cost,
            })

    return receipts
    