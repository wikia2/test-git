import tkinter as tk
import random
import math

WIDTH, HEIGHT = 900, 600
BG = '#102b43'

class FishGame:
    def __init__(self, root):
        self.root = root
        self.root.title('大鱼吃小鱼 - 海洋进化之旅')
        self.root.resizable(False, False)
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BG, highlightthickness=0)
        self.canvas.pack()
        self.keys = set()
        self.root.bind('<KeyPress>', self.key_down)
        self.root.bind('<KeyRelease>', self.key_up)
        self.root.bind('<Motion>', self.mouse_move)
        self.root.bind('<Button-1>', self.click)
        self.reset()
        self.loop()

    def reset(self):
        self.player = {'x': WIDTH/2, 'y': HEIGHT/2, 'size': 20, 'speed': 4, 'color': '#42d6c5'}
        self.score = 0
        self.level = 1
        self.exp = 0
        self.exp_goal = 10
        self.health = 3
        self.upgrades = {'速度': 0, '体型': 0, '磁力': 0, '生命': 0}
        self.fishes = []
        self.particles = []
        self.paused = False
        self.game_over = False
        self.upgrade_screen = False
        self.mouse_target = None
        self.spawn_timer = 0
        self.message = '使用 WASD 或方向键移动，吃掉比自己小的鱼！'
        for _ in range(12):
            self.spawn_fish()

    def key_down(self, event):
        self.keys.add(event.keysym.lower())
        if event.keysym.lower() == 'p' and not self.game_over and not self.upgrade_screen:
            self.paused = not self.paused
        if event.keysym.lower() == 'r' and self.game_over:
            self.reset()

    def key_up(self, event):
        self.keys.discard(event.keysym.lower())

    def mouse_move(self, event):
        self.mouse_target = (event.x, event.y)

    def click(self, event):
        if self.game_over:
            if 330 < event.x < 570 and 350 < event.y < 410:
                self.reset()
            return
        if self.upgrade_screen:
            choices = ['速度', '体型', '磁力', '生命']
            for i, name in enumerate(choices):
                y = 235 + i * 72
                if 260 < event.x < 640 and y < event.y < y + 55:
                    self.apply_upgrade(name)
                    break

    def spawn_fish(self):
        side = random.randrange(4)
        if side == 0: x, y = random.randrange(WIDTH), -25
        elif side == 1: x, y = random.randrange(WIDTH), HEIGHT + 25
        elif side == 2: x, y = -25, random.randrange(HEIGHT)
        else: x, y = WIDTH + 25, random.randrange(HEIGHT)
        size = random.randint(9, min(48, 17 + self.level * 3))
        colors = ['#ffca5c', '#ff8066', '#9b9cff', '#75df91', '#ff9bd2', '#8bd8ff']
        angle = random.random() * math.tau
        speed = random.uniform(0.7, 1.7) + self.level * 0.08
        self.fishes.append({'x': x, 'y': y, 'size': size, 'color': random.choice(colors),
                            'vx': math.cos(angle)*speed, 'vy': math.sin(angle)*speed})

    def apply_upgrade(self, name):
        self.upgrades[name] += 1
        if name == '速度': self.player['speed'] += 0.8
        elif name == '体型': self.player['size'] += 5
        elif name == '磁力': self.upgrades['磁力'] = min(5, self.upgrades['磁力'])
        elif name == '生命': self.health = min(8, self.health + 1)
        self.upgrade_screen = False
        self.message = f'升级成功：{name}！继续探索海洋！'

    def gain_exp(self, amount):
        self.exp += amount
        self.score += amount * 10
        if self.exp >= self.exp_goal:
            self.exp -= self.exp_goal
            self.level += 1
            self.exp_goal = int(self.exp_goal * 1.35) + 3
            self.upgrade_screen = True
            self.message = f'恭喜升到第 {self.level} 关！选择一项能力升级。'

    def move_player(self):
        dx = dy = 0
        if 'left' in self.keys or 'a' in self.keys: dx -= 1
        if 'right' in self.keys or 'd' in self.keys: dx += 1
        if 'up' in self.keys or 'w' in self.keys: dy -= 1
        if 'down' in self.keys or 's' in self.keys: dy += 1
        if self.mouse_target and dx == 0 and dy == 0:
            tx, ty = self.mouse_target
            dx, dy = tx-self.player['x'], ty-self.player['y']
            distance = math.hypot(dx, dy)
            if distance > 8:
                dx, dy = dx/distance, dy/distance
            else: dx = dy = 0
        length = math.hypot(dx, dy)
        if length:
            self.player['x'] += dx/length*self.player['speed']
            self.player['y'] += dy/length*self.player['speed']
        self.player['x'] = max(self.player['size'], min(WIDTH-self.player['size'], self.player['x']))
        self.player['y'] = max(self.player['size'], min(HEIGHT-self.player['size'], self.player['y']))

    def update(self):
        if self.paused or self.game_over or self.upgrade_screen:
            return
        self.move_player()
        self.spawn_timer += 1
        if self.spawn_timer > max(12, 38-self.level):
            self.spawn_fish()
            self.spawn_timer = 0
        for fish in self.fishes[:]:
            fish['x'] += fish['vx']
            fish['y'] += fish['vy']
            if fish['x'] < -70 or fish['x'] > WIDTH+70 or fish['y'] < -70 or fish['y'] > HEIGHT+70:
                self.fishes.remove(fish)
                continue
            distance = math.hypot(fish['x']-self.player['x'], fish['y']-self.player['y'])
            reach = self.player['size'] + fish['size'] * (1 + self.upgrades['磁力']*0.12)
            if distance < reach:
                if self.player['size'] >= fish['size'] * 1.12:
                    self.fishes.remove(fish)
                    self.gain_exp(max(1, fish['size']//5))
                    self.player['size'] = min(85, self.player['size'] + 0.45)
                    self.particles.append([fish['x'], fish['y'], 20, fish['color']])
                elif fish['size'] > self.player['size'] * 1.12:
                    self.health -= 1
                    self.fishes.remove(fish)
                    self.player['size'] = max(12, self.player['size']-3)
                    if self.health <= 0:
                        self.game_over = True
                        self.message = '你的冒险结束了！'
        for p in self.particles[:]:
            p[2] -= 1
            if p[2] <= 0: self.particles.remove(p)
        while len(self.fishes) < 10:
            self.spawn_fish()

    def draw_fish(self, x, y, size, color, facing=1):
        c = self.canvas
        c.create_oval(x-size, y-size*0.65, x+size, y+size*0.65, fill=color, outline='white', width=1)
        tail_x = x-size*facing
        c.create_polygon(tail_x, y, tail_x-size*0.7*facing, y-size*0.65,
                         tail_x-size*0.7*facing, y+size*0.65, fill=color, outline='white')
        eye_x = x+size*0.55*facing
        c.create_oval(eye_x-2, y-size*0.18, eye_x+2, y-size*0.18+4, fill='white', outline='')
        c.create_oval(eye_x-1, y-size*0.18+1, eye_x+1, y-size*0.18+3, fill='black', outline='')

    def draw(self):
        c = self.canvas
        c.delete('all')
        for i in range(18):
            x = (i*137 + 40) % WIDTH
            y = (i*83 + 25) % HEIGHT
            c.create_oval(x, y, x+3, y+3, fill='#31536a', outline='')
        for fish in self.fishes:
            self.draw_fish(fish['x'], fish['y'], fish['size'], fish['color'], 1 if fish['vx'] >= 0 else -1)
        self.draw_fish(self.player['x'], self.player['y'], self.player['size'], self.player['color'])
        for x, y, life, color in self.particles:
            c.create_oval(x-life/2, y-life/2, x+life/2, y+life/2, outline=color, width=2)
        c.create_rectangle(12, 12, 300, 105, fill='#071c30', outline='#47738b')
        c.create_text(25, 25, anchor='w', fill='white', font=('Arial', 13, 'bold'),
                      text=f'第 {self.level} 关   分数：{self.score}')
        c.create_text(25, 49, anchor='w', fill='#ffd36e', font=('Arial', 11),
                      text=f'经验：{self.exp}/{self.exp_goal}   生命：{"♥"*self.health}')
        c.create_text(25, 73, anchor='w', fill='#9ee9e2', font=('Arial', 10),
                      text=f'体型 {int(self.player["size"])}  |  速度 {self.player["speed"]:.1f}')
        c.create_text(WIDTH-15, 20, anchor='ne', fill='#b7dce9', font=('Arial', 10),
                      text='WASD / 方向键移动   P 暂停')
        c.create_text(WIDTH/2, HEIGHT-20, fill='#a6c8d8', font=('Arial', 10), text=self.message)
        if self.paused:
            c.create_rectangle(0, 0, WIDTH, HEIGHT, fill='#071c30', stipple='gray50', outline='')
            c.create_text(WIDTH/2, HEIGHT/2, fill='white', font=('Arial', 32, 'bold'), text='游戏暂停')
        if self.upgrade_screen:
            c.create_rectangle(0, 0, WIDTH, HEIGHT, fill='#071c30', stipple='gray50', outline='')
            c.create_text(WIDTH/2, 145, fill='#ffe18b', font=('Arial', 27, 'bold'), text='恭喜升级！')
            c.create_text(WIDTH/2, 190, fill='white', font=('Arial', 14), text='选择一项能力强化你的鱼儿')
            descriptions = ['移动速度 +0.8', '体型 +5，更容易吃掉大鱼', '捕食范围增加', '生命值恢复 +1']
            for i, name in enumerate(['速度', '体型', '磁力', '生命']):
                y = 235+i*72
                c.create_rectangle(260, y, 640, y+55, fill='#23516a', outline='#6ed9d0', width=2)
                c.create_text(285, y+17, anchor='w', fill='white', font=('Arial', 15, 'bold'), text=name)
                c.create_text(285, y+39, anchor='w', fill='#b9dce5', font=('Arial', 10), text=descriptions[i])
        if self.game_over:
            c.create_rectangle(0, 0, WIDTH, HEIGHT, fill='#071c30', stipple='gray50', outline='')
            c.create_text(WIDTH/2, 220, fill='#ff8c80', font=('Arial', 34, 'bold'), text='游戏结束')
            c.create_text(WIDTH/2, 275, fill='white', font=('Arial', 18), text=f'最终得分：{self.score}   到达关卡：{self.level}')
            c.create_rectangle(330, 350, 570, 410, fill='#287e83', outline='white', width=2)
            c.create_text(WIDTH/2, 380, fill='white', font=('Arial', 17, 'bold'), text='重新开始  (R / 点击)')

    def loop(self):
        self.update()
        self.draw()
        self.root.after(30, self.loop)

if __name__ == '__main__':
    root = tk.Tk()
    FishGame(root)
    root.mainloop()
