"""Класс Volume — объём топлива в литрах и миллилитрах без ошибок округления."""
from decimal import Decimal
from functools import total_ordering

ML_IN_LITER = 1000


@total_ordering
class Volume:
    """Объём топлива. Внутри хранится ОДНО целое число — миллилитры (self._ml)."""

    def __init__(self, liters: int = 0, milliliters: int = 0):
        """Создаёт объём.

        Не int — TypeError; отрицательный итог — ValueError.
        """
        if not isinstance(liters, int) or isinstance(liters, bool):
            raise TypeError("liters must be int")
        if not isinstance(milliliters, int) or isinstance(milliliters, bool):
            raise TypeError("milliliters must be int")
        total = liters * ML_IN_LITER + milliliters
        if total < 0:
            raise ValueError("Объём не может быть отрицательным")
        self._ml = total

    @classmethod
    def from_text(cls, text: str) -> "Volume":
        """Создаёт объём из текста чека: «18,97», «25.4», «30»."""
        if not isinstance(text, str):
            raise ValueError("Ожидается строка")
        s = text.strip().replace(",", ".")
        if not s:
            raise ValueError("Пустая строка")
        if "." in s:
            whole, _, frac = s.partition(".")
            if not whole.isdigit() or not frac.isdigit():
                raise ValueError(f"Не число: {text!r}")
            if len(frac) > 3:
                raise ValueError(f"Больше трёх знаков после запятой: {text!r}")
            liters = int(whole)
            milliliters = int(frac.ljust(3, "0"))
        else:
            if not s.isdigit():
                raise ValueError(f"Не число: {text!r}")
            liters = int(s)
            milliliters = 0
        return cls(liters, milliliters)

    @property
    def liters(self) -> int:
        """Целые литры."""
        return self._ml // ML_IN_LITER

    @property
    def milliliters(self) -> int:
        """Миллилитры сверх целых литров (0–999)."""
        return self._ml % ML_IN_LITER

    @property
    def total_ml(self) -> int:
        """Весь объём в миллилитрах."""
        return self._ml

    def to_decimal(self) -> Decimal:
        """Объём в литрах как Decimal: 18 л 970 мл -> Decimal('18.97')."""
        return Decimal(self._ml) / Decimal(ML_IN_LITER)

    def __add__(self, other):
        if not isinstance(other, Volume):
            return NotImplemented
        return Volume(milliliters=self._ml + other._ml)

    def __radd__(self, other):
        if other == 0:
            return self
        if isinstance(other, Volume):
            return other + self
        return NotImplemented

    def __sub__(self, other):
        if not isinstance(other, Volume):
            return NotImplemented
        return Volume(milliliters=self._ml - other._ml)

    def __eq__(self, other):
        if not isinstance(other, Volume):
            return NotImplemented
        return self._ml == other._ml

    def __lt__(self, other):
        if not isinstance(other, Volume):
            return NotImplemented
        return self._ml < other._ml

    def __hash__(self):
        return hash(self._ml)

    def __str__(self) -> str:
        """Для print и f-строк: Volume(26, 90) -> «26 л 90 мл»."""
        if self.milliliters == 0:
            return f"{self.liters} л"
        return f"{self.liters} л {self.milliliters} мл"

    def __repr__(self) -> str:
        return f"Volume({self.liters}, {self.milliliters})"