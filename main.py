from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, InstructionGroup
from kivy.core.window import Window
import random


class TrackRacingGame(Widget):
    def __init__(self, **kwargs):
        super(TrackRacingGame, self).__init__(**kwargs)

        self.player_speed = 0
        self.road_line_y = 0
        self.obstacles = []
        self.score = 0
        self.game_over = False
        self.speed_multiplier = 1.0

        # Параметры игрока
        self.player_w = 50
        self.player_h = 80
        self.player_x = self.width / 2 - self.player_w / 2
        self.player_y = 100

        # Отрисовка статичных элементов и игрока
        with self.canvas:
            # Фон (трава/обочина)
            Color(0.15, 0.15, 0.15)
            self.bg = Rectangle(pos=self.pos, size=self.size)

            # Дорога
            Color(0.3, 0.3, 0.3)
            self.road = Rectangle(pos=(self.width * 0.2, self.y),
                                  size=(self.width * 0.6, self.height))

            # Разметка дороги
            Color(1, 1, 1)
            self.lines = []
            for i in range(10):
                line = Rectangle(pos=(self.width / 2 - 5, i * 80),
                                 size=(10, 40))
                self.lines.append(line)

            # Машина игрока
            Color(0.1, 0.6, 0.9)
            self.player = Rectangle(pos=(self.player_x, self.player_y),
                                    size=(self.player_w, self.player_h))

            Color(0.2, 0.2, 0.2)
            self.player_window = Rectangle(pos=(self.player_x + 10, self.player_y + 15),
                                           size=(30, 20))

        # Группа для препятствий (чтобы легко очищать canvas)
        self.obstacle_group = InstructionGroup()
        self.canvas.add(self.obstacle_group)

        # Привязка к изменению размера экрана
        self.bind(pos=self.update_layout, size=self.update_layout)

        # Интерфейс (Счет и Game Over)
        self.score_label = Label(text='Счет: 0',
                                 pos=(20, self.height - 60),
                                 font_size=28, color=(1, 1, 1, 1), bold=True)
        self.add_widget(self.score_label)

        self.game_over_label = Label(text='',
                                     pos=(self.width / 2 - 150, self.height / 2),
                                     font_size=26, color=(1, 0.2, 0.2, 1), bold=True)
        self.add_widget(self.game_over_label)

        # Запуск игрового цикла (60 FPS)
        Clock.schedule_interval(self.update, 1.0 / 60.0)

    def update_layout(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size

        self.road.pos = (self.width * 0.2, self.y)
        self.road.size = (self.width * 0.6, self.height)

        self.player_x = self.width / 2 - self.player_w / 2
        self.player.pos = (self.player_x, self.player_y)
        self.player_window.pos = (self.player_x + 10, self.player_y + 15)

        self.score_label.pos = (20, self.height - 60)
        self.game_over_label.pos = (self.width / 2 - 150, self.height / 2)

    def update(self, dt):
        if self.game_over:
            return

        # Увеличение сложности и счета
        self.score += dt * 10 * self.speed_multiplier
        self.score_label.text = f'Счет: {int(self.score)}'
        self.speed_multiplier += dt * 0.01

        # Движение разметки
        self.road_line_y -= dt * 300 * self.speed_multiplier
        if self.road_line_y < -80:
            self.road_line_y = 0

        for i, line in enumerate(self.lines):
            line.pos = (self.width / 2 - 5, self.road_line_y + i * 80)

        # Движение игрока
        self.player_x += self.player_speed * dt

        road_left = self.width * 0.2 + 10
        road_right = self.width * 0.8 - self.player_w - 10

        if self.player_x < road_left:
            self.player_x = road_left
        if self.player_x > road_right:
            self.player_x = road_right

        self.player.pos = (self.player_x, self.player_y)
        self.player_window.pos = (self.player_x + 10, self.player_y + 15)

        # Движение и проверка препятствий
        for obs in self.obstacles:
            new_y = obs['y'] - dt * 250 * self.speed_multiplier
            obs['y'] = new_y
            obs['rect'].pos = (obs['x'], new_y)
            obs['window'].pos = (obs['x'] + 10, new_y + 50)

            # Проверка столкновения
            if (self.player_x < obs['x'] + 50 and
                    self.player_x + self.player_w > obs['x'] and
                    self.player_y < new_y + 80 and
                    self.player_y + self.player_h > new_y):
                self.game_over = True
                self.game_over_label.text = 'АВАРИЯ!\nНажмите для рестарта'

        # Удаление уехавших препятствий (вместе с их графикой)
        alive = []
        for obs in self.obstacles:
            if obs['y'] > -100:
                alive.append(obs)
            else:
                self.obstacle_group.remove(obs['rect'])
                self.obstacle_group.remove(obs['window'])
        self.obstacles = alive

        # Спавн новых
        if len(self.obstacles) < 2 and random.random() < 0.02 * self.speed_multiplier:
            self.spawn_obstacle()

    def spawn_obstacle(self):
        road_left = self.width * 0.2 + 10
        road_right = self.width * 0.8 - 60

        obs_x = random.uniform(road_left, road_right)
        obs_y = self.height + 50

        # Добавляем графику вражеской машины в группу
        self.obstacle_group.add(Color(0.8, 0.2, 0.2))
        rect = Rectangle(pos=(obs_x, obs_y), size=(50, 80))
        self.obstacle_group.add(rect)

        self.obstacle_group.add(Color(0.2, 0.2, 0.2))
        window = Rectangle(pos=(obs_x + 10, obs_y + 50), size=(30, 20))
        self.obstacle_group.add(window)

        self.obstacles.append({
            'x': obs_x, 'y': obs_y,
            'rect': rect, 'window': window
        })

    # Управление касаниями (мобильное)
    def on_touch_down(self, touch):
        if self.game_over:
            self.restart()
            return

        # Если нажали слева - едем влево, справа - вправо
        if touch.x < self.width / 2:
            self.player_speed = -400
        else:
            self.player_speed = 400

    def on_touch_up(self, touch):
        self.player_speed = 0

    def restart(self):
        self.obstacle_group.clear()
        self.obstacles = []
        self.score = 0
        self.speed_multiplier = 1.0
        self.player_x = self.width / 2 - self.player_w / 2
        self.player_speed = 0
        self.game_over = False
        self.game_over_label.text = ''


class RacingApp(App):
    def build(self):
        Window.clearcolor = (0.1, 0.1, 0.1, 1)
        return TrackRacingGame()


if __name__ == '__main__':
    RacingApp().run()
