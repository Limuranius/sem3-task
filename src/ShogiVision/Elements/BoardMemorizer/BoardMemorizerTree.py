from ShogiVision.extra.types import FigureBoard, DirectionBoard
from ShogiVision.Elements.Board.Move import *
from ..Board.Board import Board, BoardChangeStatus
from .BoardsTree import BoardsTree, BoardNode


class BoardMemorizerTree:
    _tree: BoardsTree

    update_status: BoardChangeStatus = BoardChangeStatus.VALID_MOVE

    _patience: int
    _patience_queue: list[Board]

    _possible_paths: list[list[Board]]


    def __init__(self, patience=None):
        """
        :patience - how many moves are stored in patience queue. None - do not use patience queue.

        Moves that could not be added to memorizer are stored in patience queue.
        If patience queue overflows then bruteforce algorithms are used to
        fill possible moves between boards in memorizer and boards in patience queue.
        If latter fails or there are more than one possible moves paths
        then memorizer throws NEED_MANUAL status and manual input needs to be performed.
        """
        self._tree = BoardsTree()

        # Inserting two sides of board since we don't know who goes first
        default_board_up = Board.default_board()
        default_board_down = Board.default_board()
        default_board_down.turn = Direction.DOWN
        self._tree.nodes_by_turn = [[BoardNode(default_board_up), BoardNode(default_board_down)]]

        self._patience = patience
        self._patience_queue = []

    def update(self, figures: FigureBoard, directions: DirectionBoard, certainty_score: float = 1.0, show=False) -> None:
        """Updates board and stores status of update in 'update_status' variable"""
        new_board = Board(figures, directions)

        if certainty_score < 0.99:
            self.update_status = BoardChangeStatus.LOW_CERTAINTY
            return

        status = self._tree.insert(new_board)
        self.update_status = status

        if show:
            import matplotlib.pyplot as plt
            plt.imshow(new_board.to_image())
            print(status)
            plt.show()

        if self._patience is not None:
            if status in [BoardChangeStatus.VALID_MOVE, BoardChangeStatus.NOTHING_CHANGED]:
                self._patience_queue = [new_board]  # Restarting queue
            else:
                self._patience_queue.append(new_board)
                if len(self._patience_queue) > self._patience:  # patience queue overflow, trying to find board inbetween
                    self.update_status = BoardChangeStatus.PATIENCE_LIMIT
                    self._fill_missing_boards()


    def get_board(self) -> Board:
        return self._tree.get_last_boards()[0]

    def get_kif(self) -> str:
        if self._patience is not None:
            for _ in range(10):  # Adding last boards
                if len(self._patience_queue) > 0:
                    self._fill_missing_boards()
                else:
                    break
        s = """手合割：平手
先手：
後手：
手数----指手----消費時間--
"""
        moves = self.get_moves()
        for i, move in enumerate(self.get_moves()):
            signature = move.to_kif(flip=moves[0].direction == Direction.DOWN)
            row_fmt = "{:>4} {}\n"
            s += row_fmt.format(i + 1, signature)

        return s

    def clear(self):
        self._tree.clear()

    def get_moves(self) -> list[Move]:
        return self._tree.move_histories()[0]

    def _fill_missing_boards(self) -> None:
        """
        Tries to fill missing boards between boards in memorizer and boards in patience queue
        """
        start_board = self.get_board()
        for i, target_board in enumerate(self._patience_queue):
            missing_boards = start_board.fill_missing_boards(target_board)
            if missing_boards is None:
                continue
            else:  # found missing boards
                if len(missing_boards) == 1:  # only one path
                    missing_boards = missing_boards[0]
                    tmp = self._patience_queue.copy()
                    tmp = tmp[i:]
                    for b in missing_boards + tmp:  # Trying to update with newly found boards and old boards from patience stack
                        self.update(b.figures, b.directions)
                else:  # multiple paths
                    self._possible_paths = missing_boards
                    self.update_status = BoardChangeStatus.AMBIGUITY
        self.update_status = BoardChangeStatus.BRUTEFORCE_FAILED

    def provide_manual_info(self, moves: list[Move]) -> None:
        """Add moves to memorizer manually"""

        board = self.get_board()

        tmp = self._patience_queue.copy()

        for move in moves:
            board = board.make_move(move)
            self.update(board.figures, board.directions)
        for b in tmp:  # Trying to update with newly found boards and old boards from patience stack
            self.update(b.figures, b.directions)


