"""Партия: падающая фигура, время, счёт и пауза."""
from model.board import Board
from model.game_rules import GameRules
from model.piece import Piece


class Game:
    """Кадр игры: begin_frame, действия игрока, end_frame.

    Фигура, которая легла, фиксируется только в end_frame, после всех
    действий кадра.
    """

    def __init__(self, settings, rng):
        self.settings = settings
        self.rng = rng
        self.rules = GameRules(settings)
        self.board = Board(settings.board_width, settings.board_height)
        self.current = self._new_piece()
        self.next = self._new_piece()
        self.score = 0
        self.lines = 0
        self.paused = False
        self.over = False
        self.fall_time = 0  # мс с последнего шага вниз
        self.frame_level = self.rules.level(0)  # уровень на начало кадра
        self.frame_grid = None  # поле с фигурой до очистки рядов
        self._landed = False

    @property
    def rows_to_next_level(self) -> int:
        return self.rules.rows_to_next_level(self.lines)

    def begin_frame(self, delta_ms: int) -> None:
        """Отсчитывает время и опускает фигуру не больше чем на клетку."""
        self.fall_time = 0 if self.paused else self.fall_time + delta_ms
        self.frame_level = self.rules.level(self.lines)
        if self.fall_time / 1000 >= self.rules.fall_speed(self.frame_level):
            self.fall_time = 0
            if not self._try_shift(0, 1):
                self._landed = True

    def toggle_pause(self) -> None:
        self.paused = not self.paused

    def move(self, direction: int) -> None:
        if not self.paused:
            self._try_shift(direction, 0)

    def soft_drop(self) -> None:
        if not self.paused:
            self._try_shift(0, 1)

    def rotate(self) -> None:
        if not self.paused:
            self.current.turn(1)
            if not self.board.fits(self.current):
                self.current.turn(-1)

    def hard_drop(self) -> None:
        """Опускает фигуру до упора и начисляет очки за каждую клетку."""
        if self.paused:
            return
        cells = 0
        while self._try_shift(0, 1):
            cells += 1
        self.score += self.rules.hard_drop_score(cells)
        self._landed = True

    def end_frame(self) -> None:
        """Запоминает поле для отрисовки и фиксирует фигуру, если она легла."""
        self.frame_grid = self.board.grid(self.current)
        if self._landed:
            self._landed = False
            self.board.lock(self.current)
            self.current = self.next
            self.next = self._new_piece()
            cleared = self.board.clear_rows()
            self.lines += cleared
            self.score += self.rules.line_score(cleared)
        self.over = self.board.lost

    def _new_piece(self) -> Piece:
        return Piece(self.settings.board_width // 2, 0, self.rng.choice(Piece.SHAPES))

    def _try_shift(self, columns: int, rows: int) -> bool:
        """Сдвигает фигуру, если место свободно."""
        self.current.shift(columns, rows)
        if self.board.fits(self.current):
            return True
        self.current.shift(-columns, -rows)
        return False
