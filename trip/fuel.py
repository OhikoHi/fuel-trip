"""Расход бензина и стоимость."""
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction

from .volume import ML_IN_LITER, Volume

KOPECK = Decimal("0.01")


def to_decimal(value: Fraction) -> Decimal:
    """Fraction -> Decimal с двумя знаками после точки (готовая функция-помощник)."""
    return (Decimal(value.numerator) / Decimal(value.denominator)).quantize(KOPECK, ROUND_HALF_UP)


def price_per_liter(receipt: dict) -> Decimal:
    """Цена литра по одному чеку."""
    # ИЗМЕНЕНО: сумма чека / литры в виде Decimal, округление до копеек
    price = receipt["cost"] / receipt["liters"].to_decimal()
    return price.quantize(KOPECK, ROUND_HALF_UP)


def avg_consumption(receipts: list) -> Decimal:
    """Средний расход бензина, л/100 км."""
    # ИЗМЕНЕНО: первый чек не входит в расход — он только наполнил бак после покупки
    # ИЗМЕНЕНО: литры всех чеков, КРОМЕ ПЕРВОГО, складываем как Volume (sum)
    liters = sum(r["liters"] for r in receipts[1:])
    # ИЗМЕНЕНО: пройденные км = пробег последнего чека минус пробег первого
    km = receipts[-1]["odometer"] - receipts[0]["odometer"]
    # ИЗМЕНЕНО: точное деление через Fraction, округление до сотых — только в конце
    return to_decimal(Fraction(liters.total_ml * 100, km * ML_IN_LITER))


def total_cost(receipts: list) -> Decimal:
    """Итоговая стоимость бензина за весь маршрут."""
    # ИЗМЕНЕНО: сумма всех чеков, первый чек тоже входит
    return sum((r["cost"] for r in receipts), Decimal("0")).quantize(KOPECK, ROUND_HALF_UP)


def cost_per_100km(receipts: list) -> Decimal:
    """Сколько стоили 100 км пути."""
    # ИЗМЕНЕНО: сумма чеков без первого / пройденные км * 100
    cost = sum((r["cost"] for r in receipts[1:]), Decimal("0"))
    km = receipts[-1]["odometer"] - receipts[0]["odometer"]
    return (cost / Decimal(km) * 100).quantize(KOPECK, ROUND_HALF_UP)


def by_region(receipts: list) -> dict:
    """Литры, рубли и средняя цена по регионам."""
    # ИЗМЕНЕНО: собираем данные по регионам
    regions = {}
    for r in receipts:
        region = r["region"]
        if region not in regions:
            regions[region] = {
                "liters": Volume(0),
                "cost": Decimal("0"),
            }
        regions[region]["liters"] = regions[region]["liters"] + r["liters"]
        regions[region]["cost"] = regions[region]["cost"] + r["cost"]

    # ИЗМЕНЕНО: считаем среднюю цену литра по региону (до копеек)
    for data in regions.values():
        data["price"] = (data["cost"] / data["liters"].to_decimal()).quantize(
            KOPECK, ROUND_HALF_UP
        )

    # ИЗМЕНЕНО: сортируем регионы от самой высокой цены к самой низкой
    return dict(
        sorted(regions.items(), key=lambda item: item[1]["price"], reverse=True)
    )