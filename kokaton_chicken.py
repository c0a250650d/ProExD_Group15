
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


def main():
    pg.display.set_caption("こうかとんチキン")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.png")
    yakitori_img = pg.image.load("fig/yakitori.png")

    bird = Bird(3, (100, 400))
    ami = Ami()

    clock = pg.time.Clock()

    # ゲームの状態
    state = 0

    # スペースキーを一度押したか
    started = False

    # スペースキーを離したか
    released = False

    while True:
        key_lst = pg.key.get_pressed()
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return 0

            # 通常終了後にEnterキーを押すと再スタート
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_RETURN and state == 1:
                    bird = Bird(3, (100, 400))
                    state = 0
                    started = False
                    released = False

        # 毎フレーム背景を描画し直す
        screen.blit(bg_img, [0, 0])

        if state == 0:
            # 網とこうかとんの更新・描画
            ami.update(screen)

            # スペースキーを押したらゲーム開始
            if key_lst[pg.K_SPACE] and not released:
                started = True

            # スペースキーを離したら操作終了
            if started and not key_lst[pg.K_SPACE]:
                released = True

            # こうかとんの更新・描画
            if not released or bird.speed > 0:
                bird.update(key_lst, screen)
            else:
                screen.blit(bird.image, bird.rect)

            # 衝突判定
            if bird.rect.colliderect(ami.rect):
                # こうかとんを消すために背景と網だけを描画し直す
                screen.blit(bg_img, [0, 0])
                ami.update(screen)
                
                # 焼き鳥の画像を表示
                yakitori_rct = yakitori_img.get_rect(center=bird.rect.center)
                screen.blit(yakitori_img, yakitori_rct)
                
                # Game Overの文字を表示
                fonto = pg.font.Font(None, 80)
                txt = fonto.render("Game Over", True, (255, 0, 0))
                screen.blit(txt, [WIDTH // 2 - 150, HEIGHT // 2])
                
                pg.display.update()
                time.sleep(3)
                state = 2

            # 網に当たらず止まったら通常終了
            elif started and released and bird.speed == 0:
                state = 1

        elif state == 1:
            # 通常のゲーム終了画面
            ami.update(screen)
            screen.blit(bird.image, bird.rect)

            fonto = pg.font.Font(None, 40)
            txt = fonto.render("Press ENTER to Restart", True, (0, 0, 0))
            screen.blit(txt, [WIDTH // 2 - 180, HEIGHT // 2 + 80])

        elif state == 2:
            # 網に衝突した場合は再スタートできない
            ami.update(screen)

            yakitori_rct = yakitori_img.get_rect(center=bird.rect.center)
            screen.blit(yakitori_img, yakitori_rct)

            fonto = pg.font.Font(None, 80)
            txt = fonto.render("Game Over", True, (255, 0, 0))
            screen.blit(txt, [WIDTH // 2 - 150, HEIGHT // 2])

        pg.display.update()
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()