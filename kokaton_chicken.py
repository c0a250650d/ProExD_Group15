import os
import random
import sys
import time
import pygame as pg

WIDTH = 1100  # ゲームウィンドウの幅
HEIGHT = 650  # ゲームウィンドウの高さ
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内か画面外かを判定し，真理値タプルを返す
    引数 obj_rct：こうかとん等のRect
    戻り値：横方向，縦方向のはみ出し判定結果（画面内：True,画面外：False）
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


class Bird(pg.sprite.Sprite):
    """
    ゲームキャラクター（こうかとん）に関するクラス
    """
    def __init__(self, num: int, xy: tuple[int, int]):
        """
        こうかとん画像Surfaceを生成する
        引数1 num：こうかとん画像ファイル名の番号
        引数2 xy：こうかとん画像の位置座標タプル
        """
        super().__init__()
        img0 = pg.transform.rotozoom(pg.image.load(f"fig/{num}.png"), 0, 2.0)
        self.image = pg.transform.flip(img0, True, False)  # 右向きに反転
        self.rect = self.image.get_rect()
        self.rect.center = xy
        
        self.speed = 0.0      # 現在の速度
        self.max_speed = 10.0 # 最大速度
        self.accel = 0.3      # 1ティック当たりの加速度
        self.decel = 0.2      # 1ティック当たりの原則度

    def update(self, key_lst: list[bool], screen: pg.Surface):
        """
        押下キーに応じてこうかとんを移動させる
        引数1 key_lst：押下キーの真理値リスト
        引数2 screen：画面Surface
        """
        if key_lst[pg.K_SPACE]:
            # スペースキーを押している間は少しずつ加速
            self.speed = min(self.speed + self.accel, self.max_speed)
        else:
            # スペースキーを離している間は少しずつ減速
            self.speed = max(self.speed - self.decel, 0.0)

        # 右方向に移動
        self.rect.move_ip(self.speed, 0)
        if check_bound(self.rect) != (True, True):
            self.rect.move_ip(-self.speed, 0)
            self.speed = 0.0  # 画面端にぶつかったら止まる(不可能だけどね)

        screen.blit(self.image, self.rect)


class Ami(pg.sprite.Sprite):
    """
    網に関するクラス
    """
    def __init__(self):
        super().__init__()
        self.image = pg.image.load("fig/ami.png")
        self.rect = self.image.get_rect()
        self.rect.center = (1000, 400)

    def update(self, screen: pg.Surface):
        screen.blit(self.image, self.rect)


class Score:
    """
    こうかとんと網の距離からスコアを算出・表示するクラス
    """
    def __init__(self, initial_bird_x):
        """
        引数:初期こうかとんの座標
        """
        self.font = pg.font.SysFont(None, 30)
        self.color = (0, 0, 255)
        self.score = 0
        self.initial_bird_x = int(initial_bird_x)  # 初期位置

    def update(self, bird: Bird | None, ami: Ami, screen: pg.Surface):
        """
        引数1:こうかとん
        引数2:網
        """
        # こうかとん動く前か、焼き鳥なった後なら0点
        if bird is None or bird.rect.centerx == self.initial_bird_x:
            self.score = 0
        else:
            diff = bird.rect.centerx - ami.rect.centerx # こうかとん座標 - 網座標
            initial_diff = self.initial_bird_x - ami.rect.centerx  # -900
            self.score = max(0, int(diff - initial_diff))

        img = self.font.render(f"Score: {self.score}", True, self.color)
        screen.blit(img, (50, 50)) #左上のスコアの表示


class Kokatyan():
    """
    こうかちゃんに関するクラス
    """
    def __init__(self):
        # 通常のこうかちゃん
        self.image = pg.image.load("fig/2.png")
        self.image = pg.transform.rotozoom(self.image, 0, 1.5)
        self.rect = self.image.get_rect()
        self.rect.center = (350, 350)

        # Game Overのこうかちゃん
        self.dead_image = pg.image.load("fig/8.png") # 悲しんでるこうかちゃん
        self.dead_image = pg.transform.rotozoom(self.dead_image, 0, 1.5)

        # リボンの読み込み
        self.ribbon = pg.image.load("fig/ribbon.png")
        self.ribbon = pg.transform.smoothscale(self.ribbon,(self.image.get_width() // 4, self.image.get_height() // 4))

        # ハートの読み込み
        self.heart = pg.image.load("fig/heart.png")
        self.heart = pg.transform.smoothscale(self.heart, (40, 40))

        # 涙の読み込み
        self.water = pg.image.load("fig/water.png")
        self.water = pg.transform.smoothscale(self.water, (45, 45))

    def update(self, score: int, screen: pg.Surface, gameover=False):
        """
        スコアやゲームオーバーに応じてこうかちゃんを表示する
        引数1 score：現在のスコア
        引数2 screen：画面Surface
        """
        # Game Overなら画像を変更
        if gameover:
            img = self.dead_image
        else:
            img = self.image

        rect = img.get_rect(center=self.rect.center)
        screen.blit(img, rect)

        # リボンをこうかちゃんの左上に表示
        ribbon_rct = self.ribbon.get_rect(topleft=(rect.left + 15, rect.top + 5))
        screen.blit(self.ribbon, ribbon_rct)

        # 涙を3つ表示
        if gameover:
            positions = [(rect.left + 20, rect.top + 40),(rect.centerx - 40, rect.top - 30),(rect.right - 100, rect.top + 40)]

            for pos in positions:
                water_rct = self.water.get_rect(topleft=pos)
                screen.blit(self.water, water_rct)

        else:
            # スコアに応じてハートの数を変更
            if score >= 600:
                num = 5
            elif score >= 500:
                num = 3
            else:
                num = 0

            # こうかちゃんの周りにハートを表示
            positions = [(-65, -100),(0, -125),(65, -100),(-75, 0),(75, 0)]

            for i in range(num):
                heart_rct = self.heart.get_rect(
                    center=(self.rect.centerx + positions[i][0], self.rect.centery + positions[i][1]))
                screen.blit(self.heart, heart_rct)


def main():
    pg.display.set_caption("こうかとんチキン")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.png")
    yakitori_img = pg.image.load("fig/yakitori.png")

    bird = Bird(3, (100, 400))
    ami = Ami()
    score = Score(bird.rect.centerx)
    kokatyan = Kokatyan()

    tmr = 0
    clock = pg.time.Clock()

    while True:
        key_lst = pg.key.get_pressed()
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return 0

        # 毎フレーム背景を描画し直す
        screen.blit(bg_img, [0, 0])

        # こうかちゃんの更新・描画
        kokatyan.update(score.score, screen)

        # 網とこうかとんの更新・描画
        ami.update(screen)
        bird.update(key_lst, screen)
        score.update(bird, ami, screen)

        # 衝突判定
        if bird.rect.colliderect(ami.rect):
            # こうかとんを消すために背景と網だけを描画し直す
            screen.blit(bg_img, [0, 0])
            ami.update(screen)

            # 焼き鳥の画像を表示
            yakitori_rct = yakitori_img.get_rect(center=bird.rect.center)
            screen.blit(yakitori_img, yakitori_rct)

            # Game Overのこうかちゃんと涙を表示
            kokatyan.update(score.score, screen, True)

            # Game Overの文字を表示
            fonto = pg.font.Font(None, 80)
            txt = fonto.render("Game Over", True, (255, 0, 0))
            screen.blit(txt, [WIDTH // 2 - 150, HEIGHT // 2])

            pg.display.update()
            time.sleep(3)
            return

        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()