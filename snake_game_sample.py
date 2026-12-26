import pyxel
import time
import random
import math
# 画面サイズ
W = 160
H = 120
CELL = 8  # 1マスの大きさ（8x8）

# グリッドのマス数
GRID_W = W // CELL  # 20
GRID_H = H // CELL  # 15

# スネークの初期状態（マス単位で管理）
snake = [(10, 7), (9, 7), (8, 7)]  # (x, y) のタプルのリスト
dx = 1  # 移動方向（x）
dy = 0  # 移動方向（y）

# エサ
food = (5, 5)

# ゲーム状態
game_over = False

game_clear = False
# スコア
score = 0
high_score = 0
ranking = []
# 移動のスピード調整用
last_move_time = time.time()

# 時間制限
start_time = time.time()
TIME_LIMIT = 30
rest_time = TIME_LIMIT
TIME_BONUS = 1
# ダッシュ
DASH_MAX = 100
dash_geuge = DASH_MAX
def reset():
    global snake,dx,dy,food,game_over,game_clear,score,start_time,rest_time,dash_geuge
    # スネークの初期状態（マス単位で管理）
    snake = [(10, 7), (9, 7), (8, 7)]  # (x, y) のタプルのリスト
    dx = 1  # 移動方向（x）
    dy = 0  # 移動方向（y）

    # エサ
    food = (5, 5)

    game_over = False
    game_clear = False

    score = 0
    start_time = time.time()
    rest_time = TIME_LIMIT
    dash_geuge = DASH_MAX
def place_food():
    """スネークの体と重ならないランダムな位置にエサを置く"""
    global food
    while True:
        x = random.randrange(GRID_W)
        y = random.randrange(GRID_H)
        if (x, y) not in snake:
            food = (x, y)
            break

def gameover(new_x,new_y):
    if new_x < 0 or new_x >= GRID_W or new_y < 0 or new_y >= GRID_H:
        return True

    # 自分の体にぶつかったらゲームオーバー
    if (new_x, new_y) in snake:
        return True

    return False

def time_calculation():
    global rest_time
    now_time = math.floor(time.time() - start_time)
    rest_time = TIME_LIMIT - now_time
    
def update():
    global dx, dy, last_move_time, game_over,game_clear,score,dash_geuge,high_score,start_time

    # クリアしたら止める（Rキーでリスタート）
    if game_clear:
        if pyxel.btn(pyxel.KEY_R):
            reset()
        return

    # 方向転換（逆走は不可にしている）
    # 向きだけを変える。移動量はいつも1マス
    if not game_over:
        time_calculation()
        if (pyxel.btnp(pyxel.KEY_LEFT) or pyxel.btnp(pyxel.KEY_A)) and dx != 1:
            dx, dy = -1, 0
        elif (pyxel.btnp(pyxel.KEY_RIGHT) or pyxel.btnp(pyxel.KEY_D)) and dx != -1:
            dx, dy = 1, 0
        elif (pyxel.btnp(pyxel.KEY_UP) or pyxel.btnp(pyxel.KEY_W)) and dy != 1:
            dx, dy = 0, -1
        elif (pyxel.btnp(pyxel.KEY_DOWN) or pyxel.btnp(pyxel.KEY_S)) and dy != -1:
            dx, dy = 0, 1

    # ダッシュ中は移動の間隔を短くする
    if pyxel.btn(pyxel.KEY_SHIFT) and dash_geuge > 0:
        interval = 0.05  # ダッシュ：0.05秒毎に1マス進む
        dash_geuge = max(0, dash_geuge - 1)
    else:
        interval = 0.1   # 通常：0.1秒毎に1マス進む
        if not pyxel.btn(pyxel.KEY_SHIFT):
            dash_geuge += 1
        dash_geuge = min(DASH_MAX,dash_geuge)

    now = time.time()
    

    if now - last_move_time < interval:
        return
    
    last_move_time = now

    # 新しい頭の位置
    head_x, head_y = snake[0]
    new_x = head_x + dx
    new_y = head_y + dy

    # すでにゲームオーバーなら止める（Rキーでリスタート）
    if game_over:
        if pyxel.btn(pyxel.KEY_R):
            reset()
        return

    # ぶつかったら、その1回だけランキングに追加する
    if gameover(new_x,new_y):
        game_over = True
        ranking.append(score // 2)  # ゲームオーバーはスコア半分
        high_score = max(ranking)   # ランキングの中で一番大きい値
        return
    if rest_time <= 0 and not game_over:
        game_clear = True
        ranking.append(score)
        high_score = max(ranking)   # ランキングの中で一番大きい値
        return

    # 頭を先頭に追加
    snake.insert(0, (new_x, new_y))

    # エサを食べたかどうか
    if (new_x, new_y) == food:
        # 体を伸ばす
        score += 10
        start_time += TIME_BONUS
        place_food()
    else:
        # 何も食べていないので、しっぽを削除して長さを保つ
        snake.pop()

def draw():
    pyxel.cls(0)

    # エサの描画
    fx, fy = food
    pyxel.rect(fx * CELL, fy * CELL, CELL, CELL, 8)

    # スネークの描画
    for i, (x, y) in enumerate(snake):
        color = 11 if i == 0 else 7  # 頭だけ色を変える
        pyxel.rect(x * CELL, y * CELL, CELL, CELL, color)

    pyxel.text(0,0,f"score:{score}",7)
    pyxel.text(0,10,f"time:{rest_time}",7)
    pyxel.text(0,20,f"high_score:{high_score}",7)
    pyxel.text(0,30,f"dash_geauge:{dash_geuge}",7)
    pyxel.rect(3,40,30,5,13)
    pyxel.rect(3,40,30 * dash_geuge / DASH_MAX, 5,7)
    if game_over:
        pyxel.text(60,60,"game_over",8)
        pyxel.text(47,70,"R key is restart",8)
    if game_clear:
        pyxel.text(60,60,"game_clear",10)
        pyxel.text(47,70,"R key is restart",10)

# ゲーム開始
pyxel.init(W, H, title="Snake Sample")
pyxel.run(update, draw)