import curses
import random
import time

# --- 테트로미노 모양 및 색상 정의 ---
SHAPES = [
    # I
    [[1, 1, 1, 1]],
    # T
    [[0, 1, 0], [1, 1, 1]],
    # L
    [[1, 0, 0], [1, 1, 1]],
    # J
    [[0, 0, 1], [1, 1, 1]],
    # S
    [[0, 1, 1], [1, 1, 0]],
    # Z
    [[1, 1, 0], [0, 1, 1]],
    # O
    [[1, 1], [1, 1]]
]

COLORS = [1, 2, 3, 4, 5, 6, 7]  # curses에서 사용할 색상 쌍 번호

# --- 게임 보드 상수 ---
BOARD_HEIGHT = 20
BOARD_WIDTH = 10

class Piece:
    def __init__(self, x, y, shape_id):
        self.x = x
        self.y = y
        self.shape = SHAPES[shape_id]
        self.color = COLORS[shape_id]
        self.rotation = 0

def create_grid(locked_positions={}):
    """게임 그리드를 생성합니다."""
    grid = [[0 for _ in range(BOARD_WIDTH)] for _ in range(BOARD_HEIGHT)]
    for y in range(BOARD_HEIGHT):
        for x in range(BOARD_WIDTH):
            if (x, y) in locked_positions:
                grid[y][x] = locked_positions[(x, y)]
    return grid

def get_shape():
    """새로운 테트로미노 조각을 무작위로 가져옵니다."""
    return Piece(BOARD_WIDTH // 2, 0, random.randint(0, len(SHAPES) - 1))

def convert_shape_format(piece):
    """조각의 모양을 보드 좌표로 변환합니다."""
    positions = []
    shape_format = piece.shape
    for y, row in enumerate(shape_format):
        for x, col in enumerate(row):
            if col:
                positions.append((piece.x + x, piece.y + y))
    return positions

def valid_space(piece, grid):
    """조각이 현재 위치에 있을 수 있는지 확인합니다."""
    for x, y in convert_shape_format(piece):
        if not (0 <= x < BOARD_WIDTH and 0 <= y < BOARD_HEIGHT):
            return False
        if grid[y][x] != 0:
            return False
    return True

def check_lost(positions):
    """게임 오버 조건을 확인합니다."""
    for x, y in positions:
        if y < 1:
            return True
    return False

def clear_rows(grid, locked):
    """꽉 찬 줄을 지우고 위에 있는 줄을 내립니다."""
    inc = 0
    full_rows = []
    for i in range(len(grid) - 1, -1, -1):
        if 0 not in grid[i]:
            inc += 1
            full_rows.append(i)
            for j in range(len(grid[i])):
                if (j, i) in locked:
                    del locked[(j, i)]

    if inc > 0:
        for i in sorted(full_rows):
            for x, y in sorted(list(locked), key=lambda k: k[1])[::-1]:
                if y < i:
                    new_pos = (x, y + 1)
                    locked[new_pos] = locked.pop((x, y))
    return inc

def draw_window(surface, grid, score=0):
    """게임 창과 보드를 그립니다."""
    surface.clear()
    sh, sw = surface.getmaxyx()
    top_left_x = (sw - BOARD_WIDTH * 2) // 2
    top_left_y = (sh - BOARD_HEIGHT) // 2

    # Tetris 제목
    surface.addstr(2, sw // 2 - len("Tetris") // 2, "Tetris")
    # 점수
    surface.addstr(4, sw // 2 - len(f"Score: {score}") // 2, f"Score: {score}")

    # 게임 보드 그리기
    for y, row in enumerate(grid):
        for x, val in enumerate(row):
            if val != 0:
                surface.addstr(top_left_y + y, top_left_x + x * 2, "■", curses.color_pair(val))

    # 보드 테두리
    for y in range(BOARD_HEIGHT):
        surface.addstr(top_left_y + y, top_left_x - 2, "|")
        surface.addstr(top_left_y + y, top_left_x + BOARD_WIDTH * 2, "|")
    surface.addstr(top_left_y + BOARD_HEIGHT, top_left_x - 2, "+" + "-" * (BOARD_WIDTH * 2 + 1) + "+")

    surface.refresh()

def main(stdscr):
    curses.curs_set(0)
    curses.start_color()
    # 색상 쌍 초기화
    curses.init_pair(1, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_BLUE, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_WHITE, curses.COLOR_BLACK)
    curses.init_pair(4, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.init_pair(5, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(6, curses.COLOR_MAGENTA, curses.COLOR_BLACK)
    curses.init_pair(7, curses.COLOR_RED, curses.COLOR_BLACK)

    stdscr.nodelay(1)
    stdscr.timeout(200)

    locked_positions = {}
    grid = create_grid(locked_positions)

    change_piece = False
    run = True
    current_piece = get_shape()
    next_piece = get_shape()
    score = 0
    fall_time = time.time()
    fall_speed = 0.5

    while run:
        grid = create_grid(locked_positions)

        # 블록 하강
        if time.time() - fall_time > fall_speed:
            current_piece.y += 1
            if not valid_space(current_piece, grid):
                current_piece.y -= 1
                change_piece = True
            fall_time = time.time()

        # 사용자 입력 처리
        key = stdscr.getch()
        if key == ord('q'):
            run = False
        elif key == curses.KEY_LEFT:
            current_piece.x -= 1
            if not valid_space(current_piece, grid):
                current_piece.x += 1
        elif key == curses.KEY_RIGHT:
            current_piece.x += 1
            if not valid_space(current_piece, grid):
                current_piece.x -= 1
        elif key == curses.KEY_DOWN:
            current_piece.y += 1
            if not valid_space(current_piece, grid):
                current_piece.y -= 1
        elif key == curses.KEY_UP:
            # 회전
            original_shape = current_piece.shape
            current_piece.shape = list(zip(*current_piece.shape[::-1]))
            if not valid_space(current_piece, grid):
                current_piece.shape = original_shape

        shape_pos = convert_shape_format(current_piece)

        # 그리드에 현재 조각 그리기
        for x, y in shape_pos:
            if y > -1:
                grid[y][x] = current_piece.color

        if change_piece:
            for x, y in shape_pos:
                locked_positions[(x, y)] = current_piece.color
            current_piece = next_piece
            next_piece = get_shape()
            change_piece = False
            score += clear_rows(grid, locked_positions) * 10
            if check_lost(locked_positions):
                run = False

        draw_window(stdscr, grid, score)

    # 게임 오버 메시지
    stdscr.clear()
    sh, sw = stdscr.getmaxyx()
    msg = "Game Over"
    stdscr.addstr(sh // 2, sw // 2 - len(msg) // 2, msg)
    stdscr.refresh()
    time.sleep(2)

if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except curses.error as e:
        print(f"터미널이 curses를 지원하지 않거나 너무 작습니다: {e}")
