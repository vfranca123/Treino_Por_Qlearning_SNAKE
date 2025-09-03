
import curses
import random
import time
import locale

locale.setlocale(locale.LC_ALL, '')

# Dimensões internas do jogo (área sem borda)
HEIGHT = 20
WIDTH = 40

INITIAL_SNAKE_LENGTH = 3

# Tempo inicial entre quadros (ms). Quanto menor, mais rápido.
INITIAL_DELAY = 120

# A cada SPEED_STEP pontos a velocidade aumenta (delay diminui em DELAY_DECREMENT ms)
SPEED_STEP = 5
DELAY_DECREMENT = 8
MIN_DELAY = 30  # menor delay permitido (ms)

def place_food(snake):
    """Coloca a comida em uma posição aleatória que não colida com a cobra."""
    while True:
        y = random.randint(1, HEIGHT)
        x = random.randint(1, WIDTH)
        if (y, x) not in snake:
            return (y, x)

def game_over_screen(win, score):
    """Mostra mensagem de Game Over (não limpa a tela)."""
    msg1 = " GAME OVER "
    msg2 = f" Score: {score} "
    msg3 = " R = Reiniciar   Q = Sair "
    # centraliza mensagens horizontalmente levando em conta a largura interna
    win.addstr(HEIGHT//2 - 1, (WIDTH - len(msg1))//2, msg1)
    win.addstr(HEIGHT//2,     (WIDTH - len(msg2))//2, msg2)
    win.addstr(HEIGHT//2 + 1, (WIDTH - len(msg3))//2, msg3)
    win.refresh()

def wait_restart_or_quit(win):
    """Aguarda R ou Q (bloqueante). Retorna 'restart' ou 'quit'."""
    win.nodelay(0)
    while True:
        ch = win.getch()
        if ch in (ord('r'), ord('R')):
            win.nodelay(1)
            return 'restart'
        elif ch in (ord('q'), ord('Q')):
            win.nodelay(1)
            return 'quit'

def main(stdscr):
    # inicialização
    curses.curs_set(0)  # oculta cursor
    stdscr.nodelay(0)
    stdscr.clear()

    # cria janela com borda: tamanho total = area interna + bordas (2)
    win = curses.newwin(HEIGHT + 2, WIDTH + 2, 0, 0)
    win.keypad(True)
    win.timeout(INITIAL_DELAY)

    # cobra inicial centralizada, indo para a direita
    start_y = HEIGHT // 2
    start_x = WIDTH  // 2
    snake = [(start_y, start_x - i) for i in range(INITIAL_SNAKE_LENGTH)]
    direction = (0, 1)  # dy, dx (direção para a direita)

    score = 0
    delay = INITIAL_DELAY
    food = place_food(snake)
    paused = False

    # desenha estado inicial
    win.border()
    win.addstr(0, 2, f' Score: {score} ')
    win.addch(food[0], food[1], '@')
    for i, (y, x) in enumerate(snake):
        ch = 'O' if i == 0 else 'o'
        win.addch(y, x, ch)

    while True:
        key = win.getch()

        # interprete tecla para nova direção (setas ou WASD)
        new_dir = None
        if key in (curses.KEY_UP, ord('w'), ord('W')):
            new_dir = (-1, 0)
        elif key in (curses.KEY_DOWN, ord('s'), ord('S')):
            new_dir = (1, 0)
        elif key in (curses.KEY_LEFT, ord('a'), ord('A')):
            new_dir = (0, -1)
        elif key in (curses.KEY_RIGHT, ord('d'), ord('D')):
            new_dir = (0, 1)
        elif key in (ord('p'), ord('P')):
            # pausa/resume
            paused = not paused
            if paused:
                win.addstr(HEIGHT//2, WIDTH//2 - 5, " PAUSED ")
            else:
                win.addstr(HEIGHT//2, WIDTH//2 - 5, "       ")
            win.refresh()
            continue
        elif key in (ord('q'), ord('Q')):
            # sair imediatamente
            break

        # impede inversão imediata (ex.: direita -> esquerda)
        if new_dir:
            if (new_dir[0] == -direction[0] and new_dir[1] == -direction[1]):
                pass
            else:
                direction = new_dir

        if paused:
            continue

        # calcula nova cabeça
        new_head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

        # colisão com parede?
        if (new_head[0] == 0 or new_head[0] == HEIGHT + 1 or
            new_head[1] == 0 or new_head[1] == WIDTH + 1):
            game_over_screen(win, score)
            cmd = wait_restart_or_quit(win)
            if cmd == 'restart':
                # reinicia estado
                snake = [(start_y, start_x - i) for i in range(INITIAL_SNAKE_LENGTH)]
                direction = (0, 1)
                score = 0
                delay = INITIAL_DELAY
                food = place_food(snake)
                win.clear()
                win.border()
                win.addstr(0, 2, f' Score: {score} ')
                for i, (y, x) in enumerate(snake):
                    ch = 'O' if i == 0 else 'o'
                    win.addch(y, x, ch)
                win.addch(food[0], food[1], '@')
                win.timeout(delay)
                continue
            else:
                break

        # colisão com o próprio corpo?
        if new_head in snake:
            game_over_screen(win, score)
            cmd = wait_restart_or_quit(win)
            if cmd == 'restart':
                snake = [(start_y, start_x - i) for i in range(INITIAL_SNAKE_LENGTH)]
                direction = (0, 1)
                score = 0
                delay = INITIAL_DELAY
                food = place_food(snake)
                win.clear()
                win.border()
                win.addstr(0, 2, f' Score: {score} ')
                for i, (y, x) in enumerate(snake):
                    ch = 'O' if i == 0 else 'o'
                    win.addch(y, x, ch)
                win.addch(food[0], food[1], '@')
                win.timeout(delay)
                continue
            else:
                break

        # move: insere nova cabeça
        snake.insert(0, new_head)

        ate_food = (new_head == food)
        if ate_food:
            score += 1
            food = place_food(snake)
            # aumenta velocidade a cada SPEED_STEP pontos
            if score % SPEED_STEP == 0 and delay > MIN_DELAY:
                delay = max(MIN_DELAY, delay - DELAY_DECREMENT)
            win.timeout(delay)
        else:
            # remove a cauda (mover)
            tail = snake.pop()
            # apaga gráfico da cauda
            win.addch(tail[0], tail[1], ' ')

        # desenha cabeça, corpo, comida e placar
        win.addch(snake[0][0], snake[0][1], 'O')
        if len(snake) > 1:
            win.addch(snake[1][0], snake[1][1], 'o')
        win.addch(food[0], food[1], '@')
        win.addstr(0, 2, f' Score: {score} ')
        win.refresh()

    # finaliza curses
    curses.endwin()

if __name__ == '__main__':
    curses.wrapper(main)


