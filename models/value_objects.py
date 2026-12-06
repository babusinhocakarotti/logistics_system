from dataclasses import dataclass


@dataclass(frozen=True)
class Weight:
    """Değiştirilemez (Immutable) Ağırlık Value Object sınıfı."""

    value: float
    unit: str = "kg"

    VALID_UNITS = ("kg", "g")

    def __post_init__(self):
        if not isinstance(self.value, (int, float)) or isinstance(self.value, bool):
            raise TypeError("Ağırlık değeri sayısal olmalıdır.")
        if self.value < 0:
            raise ValueError("Ağırlık negatif olamaz.")
        if self.unit not in self.VALID_UNITS:
            raise ValueError(f"Geçersiz birim: '{self.unit}'. Geçerli birimler: {self.VALID_UNITS}")
        object.__setattr__(self, "value", round(float(self.value), 4))

    def _check_compatible(self, other: object):
        if not isinstance(other, Weight):
            raise TypeError(f"Weight yalnızca başka bir Weight nesnesiyle işleme girebilir, '{type(other).__name__}' ile değil.")
        if self.unit != other.unit:
            raise ValueError(f"Uyumsuz birimler: '{self.unit}' ve '{other.unit}' doğrudan işleme giremez.")

    def __add__(self, other: "Weight") -> "Weight":
        self._check_compatible(other)
        return Weight(self.value + other.value, self.unit)

    def __sub__(self, other: "Weight") -> "Weight":
        self._check_compatible(other)
        result = self.value - other.value
        if result < 0:
            raise ValueError("Çıkarma işlemi sonucu negatif ağırlık olamaz.")
        return Weight(result, self.unit)

    def __lt__(self, other: "Weight") -> bool:
        self._check_compatible(other)
        return self.value < other.value

    def __le__(self, other: "Weight") -> bool:
        self._check_compatible(other)
        return self.value <= other.value

    def __gt__(self, other: "Weight") -> bool:
        self._check_compatible(other)
        return self.value > other.value

    def __ge__(self, other: "Weight") -> bool:
        self._check_compatible(other)
        return self.value >= other.value

    def to_kg(self) -> "Weight":
        if self.unit == "kg":
            return self
        return Weight(self.value / 1000.0, "kg")

    def __str__(self) -> str:
        return f"{self.value} {self.unit}"