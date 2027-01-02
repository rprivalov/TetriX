"""Места для надписей, идущие столбцом."""


class SlotCursor:
    """Выдаёт места по порядку. Сбрасывается в начале каждого кадра."""

    def __init__(self, origin: tuple, step: int, count: int, reserved: tuple = ()):
        self.origin = origin
        self.step = step
        self.count = count
        self.reserved = reserved  # места вне очереди
        self.reset()

    def reset(self) -> None:
        self.pointer = 1

    def take(self, slot=None) -> int:
        """Занимает место и возвращает его номер.

        Без slot берётся следующее место. Явный номер 1..count переставляет
        очередь за него, место из reserved очередь не меняет.
        """
        if slot is None:
            slot = self.pointer
            if slot > self.count:
                raise ValueError(f"свободных мест нет: {slot} из {self.count}")
        elif type(slot) is not int:
            raise ValueError(f"номер места должен быть целым: {slot!r}")
        elif slot in self.reserved:
            return slot
        elif not 1 <= slot <= self.count:
            raise ValueError(f"номер места вне диапазона 1..{self.count}: {slot}")
        self.pointer = slot + 1
        return slot

    def position(self, slot: int) -> tuple:
        """Координаты (x, y) места с номером slot."""
        x, y = self.origin
        return (x, y + (slot - 1) * self.step)
