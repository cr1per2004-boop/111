import math
import random
import json
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pygame



def _resource_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def _data_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


_RES = _resource_dir()

WIDTH, HEIGHT = 800, 600
CENTER = pygame.Vector2(WIDTH // 2, HEIGHT // 2)
CENTER_CATCH_RADIUS = 80

FPS = 60
WAVE_INTERVAL_SECONDS = 20
INITIAL_LIVES = 3
SCORE_PER_BUG = 10
WAVE_COUNTS = [3, 5, 7, 10]
BASE_BUG_SPEED = 55.0
SPEED_BOOST_PER_WAVE = 1.10
MAX_WAVES = 5
FREEZE_DURATION_SECONDS = 3.0
BOMB_RADIUS = 110
POISON_IMAGE_FILE = _RES / "полная банка.png"
POISON_EMPTY_IMAGE_FILE = _RES / "путсая банка.png"
BACKGROUND_IMAGE_FILE = _RES / "seedream-4.5_сделай_у_куста_стебли_и_листья_что_бы_он_не_в-0.jpg"
FIELD_IMAGE_FILE = _RES / "поле.png"
PLAIN_BG_IMAGE_FILE = _RES / "фон вместо зеленого.png"
BUSH_IMAGE_FILE = _RES / "куст.png"
BUSH_SPRITE_SCALE_FACTOR = 0.86
BUG_IMAGE_FILES: dict[str, Path] = {
    "normal": _RES / "жук обычный.png",
    "fast": _RES / "красный жук который маленький.png",
    "tank": _RES / "жук танк.png",
    "zigzag": _RES / "жук который туда сюда ходит.png",
}
BUG_RADIUS_BY_TYPE: dict[str, int] = {"normal": 14, "fast": 12, "tank": 17, "zigzag": 13}
BUG_SPRITE_SCALE = 2.0
BUG_SPRITE_TYPE_SCALE: dict[str, float] = {
    "normal": 2.0,
    "fast": 0.7,
    "tank": 1.0,
    "zigzag": 1.0,
}
BUG_SPRITE_ANGLE_OFFSET = -90.0

SETTINGS_MEME_IMAGE_FILE = _RES / "soviet-meme-fucking-jackal-v0-z2lt0gctu4ge1.png"
GRAPHICS_QUALITY_MAX = 8

GAME_HUD_TEXT = (252, 245, 218)
GAME_HUD_OUTLINE = (38, 42, 30)
_HUD_OUTLINE_OFFSETS: tuple[tuple[int, int], ...] = (
    (1, 0),
    (-1, 0),
    (0, 1),
    (0, -1),
    (1, 1),
    (1, -1),
    (-1, 1),
    (-1, -1),
)
TUTORIAL_TEXT_COLOR = (255, 255, 255)

UI_SHELF_TOP = 36
UI_SLOT_Y = UI_SHELF_TOP - 8
POISON_BUTTON_X = 650
POISON_BUTTON_Y = UI_SHELF_TOP - 14
BONUS_FIELD_MIN_Y = UI_SHELF_TOP + 56
BONUS_SLOT_CELL_W, BONUS_SLOT_CELL_H = 86, 38
BONUS_SHELF_ICON_MAX_W = BONUS_SLOT_CELL_W - 4
BONUS_SHELF_ICON_MAX_H = BONUS_SLOT_CELL_H - 4
BONUS_SHELF_FREEZE_FILE = _RES / "заморозка.png"
BONUS_SHELF_BOMB_FILE = _RES / "бомба.png"
BONUS_SHELF_LIFE_YES_FILE = _RES / "лечение растений когда есть.png"
BONUS_SHELF_LIFE_NO_FILE = _RES / "иконка бонуса лечения когда нету.png"
TUTORIAL_TOP_SPAWN_Y = 232
TUTORIAL_CENTER_SPAWN_Y = 260
TUTORIAL_LOW_ROW_Y = 292

SETTINGS_TITLE_CY = 46
SETTINGS_LANG_CY = 74
SETTINGS_LANG_TRIGGER_Y = 88
SETTINGS_LANG_TRIGGER_H = 38
SETTINGS_MEME_TOP = 252
SETTINGS_MEME_MAX_H = 118
SETTINGS_GFX_TRACK_Y = 382
SETTINGS_SOUND_Y = 432
SETTINGS_HINTS_Y = 478
BACK_BUTTON_Y = 532

LANG_RU = "ru"
LANG_OCS = "ocs"
LANG_MAYA = "maya"


def _ocs_stylize(s: str) -> str:
    out = s
    out = out.replace("Назад в меню", "Назадъ въ меню")
    out = out.replace("Выберите", "Избери")
    out = out.replace("Выход", "Исходъ")
    out = out.replace("Закрыть", "Затвори")
    out = out.replace("Играть", "Играти")
    out = out.replace("Обучение", "Научєніє")
    out = out.replace("обучение", "научєніє")
    out = out.replace("ОБУЧЕНИЕ", "НАУЧЕНІЄ")
    out = out.replace(
        "Начать научєніє",
        "Начати научєніє",
    )
    out = out.replace(
        "Начать обучение",
        "Начати научєніє",
    )
    out = out.replace("Учебные", "Научны")
    out = out.replace("Учебная", "Научна")
    out = out.replace("учебные", "научны")
    out = out.replace("учебная", "научна")
    out = out.replace("Очки", "Очкы")
    out = out.replace("очки", "очкы")
    out = out.replace("Жуков", "Чрьвій")
    out = out.replace("жуков", "чрьвій")
    out = out.replace("жуки", "чрьвіє")
    out = out.replace("жука", "чрьва")
    out = out.replace("Жук", "Чрьвъ")
    out = out.replace("жук", "чрьвъ")
    out = out.replace("Заморозка", "Стъдь")
    out = out.replace("заморозка", "стъдь")
    out = out.replace("Настройки", "Ставлєнія")
    out = out.replace("Шаг ", "Шагъ ")
    out = out.replace("Шаг", "Шагъ")
    return out


_RU_UI: dict[str, str] = {
    "menu_title": "ЗАЩИТА ОТ ВРЕДИТЕЛЕЙ",
    "menu_subtitle": "Выберите действие:",
    "play": "Играть",
    "tutorial": "Обучение",
    "stats": "Статистика",
    "exit": "Выход",
    "back_menu": "Назад в меню",
    "tutorial_title": "ОБУЧЕНИЕ",
    "tutorial_start": "Начать обучение",
    "tut_score": "Учебные очки: {score}",
    "tut_lives": "Учебные жизни: {lives}",
    "tut_freeze": "Учебная заморозка: {t} с",
    "stats_title": "СТАТИСТИКА",
    "stats_games": "Сыграно игр: {n}",
    "stats_best": "Лучший счет: {n}",
    "stats_total": "Суммарный счет: {n}",
    "stats_kills": "Уничтожено жуков: {n}",
    "stats_reached": "Пропущено к кусту: {n}",
    "stats_avg": "Средний счет за игру: {n}",
    "stats_history": "История игр (колесико мыши):",
    "stats_empty": "Пока нет сыгранных игр",
    "hist_line": "#{idx}  {date}  {pts}{s}  {bugs}{k}  {skip}{r}  {wave}{w}  {time}{d} с",
    "hist_pts": "очки:",
    "hist_bugs": "жуки:",
    "hist_skip": "пропущено:",
    "hist_wave": "волна:",
    "hist_time": "время:",
    "hud_score": "Очки: {score}",
    "hud_lives": "Жизни: {lives}",
    "hud_wave": "Волна: {wave}",
    "hud_wave_final": "До следующей волны: финальная",
    "hud_wave_timer": "До следующей волны: {n} с",
    "hud_freeze": "Заморозка: {t} с",
    "game_win": "ПОБЕДА!",
    "game_over": "ИГРА ОКОНЧЕНА",
    "final_score": "Итоговые очки: {score}",
    "again": "Заново",
    "to_menu": "В меню",
    "quit_confirm_title": "Выйти в главное меню?",
    "quit_confirm_yes": "Да",
    "quit_confirm_no": "Нет",
    "settings": "Настройки",
    "settings_title": "Настройки",
    "lang_section": "Язык интерфейса",
    "lang_ru": "Русский",
    "lang_ocs": "Старославянский",
    "lang_maya": "Язык майя",
    "opt_sound": "Звук: {state}",
    "on": "вкл.",
    "off": "выкл.",
    "opt_hints": "Подсказки в обучении: {state}",
    "opt_graphics": "Графика (влево лучше → вправо хуже)",
    "close": "Закрыть",
    "tut_intro_0": "Сейчас вы пройдете короткое интерактивное обучение.",
    "tut_intro_1": "Стрелки подскажут, куда смотреть и что нажимать.",
    "tut_intro_2": "Шаг 1: уничтожьте быстрого жука.",
    "tut_intro_3": "Шаг 2: дайте жуку дойти до куста (если кликните - появится новый).",
    "tut_intro_4": "Шаг 3: уничтожьте жука-танка (2 клика).",
    "tut_intro_5": "Шаг 4: поймайте зигзаг-жука.",
    "tut_intro_6": "Шаг 5: заморозка останавливает жуков на время, но отнимает одну жизнь растения.",
    "tut_intro_7": "Шаг 6: нажмите бонус +1 жизнь.",
    "tut_intro_8": "Шаг 7: нажмите бонус Bomb, чтобы убрать жуков рядом.",
    "tut_intro_9": "Шаг 8: кликните по банке яда — уничтожатся все жуки (1 раз за игру).",
    "tut_s1": "Шаг 1/8: Кликните по быстрому жуку.",
    "tut_s2": "Шаг 2/8: Не кликайте, дайте жуку доползти до куста.",
    "tut_s3": "Шаг 3/8: Уничтожьте жука-танка (ему нужно 2 клика).",
    "tut_s4": "Шаг 4/8: Поймайте зигзаг-жука.",
    "tut_s5": "Шаг 5/8: Перетащите заморозку с полки на поле.",
    "tut_s5_tip": "Жуки остановятся на время. За использование списывается 1 жизнь растения.",
    "tut_s6": "Шаг 6/8: Перетащите бонус +1 жизнь из полки.",
    "tut_s6_tip": "Этот бонус сразу увеличивает жизни на 1.",
    "tut_s7": "Шаг 7/8: Перетащите Bomb (B) на группу жуков.",
    "tut_s7_tip": "Бомба уничтожает всех жуков в радиусе взрыва.",
    "tut_s8": "Шаг 8/8: Кликните по банке яда (как в игре).",
    "tut_s8_tip": "Уничтожает всех жуков на экране один раз за игру.",
    "tut_done": "Обучение завершено! Вы готовы к игре.",
    "tut_done_tip": "Нажмите «Играть» в главном меню для старта.",
}

_OCS_UI: dict[str, str] = {k: _ocs_stylize(v) for k, v in _RU_UI.items()}
_OCS_UI["menu_title"] = (
    "ЗАЩИТА ОТЪ ВРЯДІТЕЛЕЙ"
)
_OCS_UI["tutorial_title"] = "НАУЧЕНІЄ"
_OCS_UI["tutorial_start"] = "Начати научєніє"
_OCS_UI["tut_done_tip"] = (
    "Нажмите «Играти» въ "
    "главномъ меню для старта."
)

_MAYA_UI: dict[str, str] = {
    "menu_title": "K'AS CH'AJIK K'AHANO'OB",
    "menu_subtitle": "Teech ta'al ba'ax:",
    "play": "Ch'a'aj",
    "tutorial": "K'am k'expik",
    "stats": "Túumben ts'íibo'ob",
    "exit": "Sal",
    "back_menu": "Tu'ux menú",
    "tutorial_title": "K'EXP",
    "tutorial_start": "Ch'a'aj k'exp",
    "tut_score": "K'exp puntos: {score}",
    "tut_lives": "K'exp kuxtal: {lives}",
    "tut_freeze": "K'exp séenk: {t} c",
    "stats_title": "TS'ÍIB",
    "stats_games": "U ts'íibo'ob k'ay: {n}",
    "stats_best": "Núukul puntos: {n}",
    "stats_total": "Muk'yaj puntos: {n}",
    "stats_kills": "K'ahano'ob xch'íik: {n}",
    "stats_reached": "Tu meentik ka'anal: {n}",
    "stats_avg": "Puntos máako'ob: {n}",
    "stats_history": "K'ay ts'íib (xiik' k'wheel):",
    "stats_empty": "Ma' k'ay ts'íib",
    "hist_line": "#{idx}  {date}  {pts}{s}  {bugs}{k}  {skip}{r}  {wave}{w}  {time}{d} c",
    "hist_pts": "puntos:",
    "hist_bugs": "k'ahano'ob:",
    "hist_skip": "ts'íik:",
    "hist_wave": "wáala':",
    "hist_time": "k'iin:",
    "hud_score": "Puntos: {score}",
    "hud_lives": "Kuxtal: {lives}",
    "hud_wave": "Wáala': {wave}",
    "hud_wave_final": "Ts'ook wáala':",
    "hud_wave_timer": "K'áat wáala': {n} c",
    "hud_freeze": "Séenk: {t} c",
    "game_win": "¡TS'O'OK!",
    "game_over": "K'AY TS'O'OK",
    "final_score": "Ts'ook puntos: {score}",
    "again": "Tu'ux",
    "to_menu": "Menú",
    "quit_confirm_title": "¿K'áat tu menú?",
    "quit_confirm_yes": "Je'el",
    "quit_confirm_no": "Ma'",
    "settings": "Ba'ax k'óoltik",
    "settings_title": "Ba'ax k'óoltik",
    "lang_section": "T'aan",
    "lang_ru": "Rus",
    "lang_ocs": "Staroslav",
    "lang_maya": "Maya'",
    "opt_sound": "K'ay: {state}",
    "on": "ch'a'",
    "off": "chúun",
    "opt_hints": "K'exp k'áat: {state}",
    "opt_graphics": "Pixan: ichil k'áat, pa'al ma' k'áat",
    "close": "Ts'íik",
    "tut_intro_0": "K'am k'exp kúuts.",
    "tut_intro_1": "K'íiwik k'áat ba'ax tu'ux.",
    "tut_intro_2": "1: Ch'aj k'ahan ráapid.",
    "tut_intro_3": "2: Ma' ch'aj — chúun tu ka'anal.",
    "tut_intro_4": "3: Ch'aj k'ahan tank (ka'p'éel ch'aj).",
    "tut_intro_5": "4: Ch'aj k'ahan zigzag.",
    "tut_intro_6": "5: Freeze séenk k'ahan; pay tu kuxtal -1.",
    "tut_intro_7": "6: +1 kuxtal.",
    "tut_intro_8": "7: Bomb — ch'aj k'ahano'ob.",
    "tut_intro_9": "8: Ch'aj k'aba' yaak — ch'aj tuláakal (ju'un).",
    "tut_s1": "1/8: Ch'aj k'ahan ráapid.",
    "tut_s2": "2/8: Ma' ch'aj — chúun tu ka'anal.",
    "tut_s3": "3/8: Ch'aj tank (ka'p'éel ch'aj).",
    "tut_s4": "4/8: Ch'aj zigzag.",
    "tut_s5": "5/8: Freeze tu polica' tu k'íiw.",
    "tut_s5_tip": "K'ahano'ob séenk. Pay: -1 kuxtal tu máak.",
    "tut_s6": "6/8: +1 kuxtal tu polica'.",
    "tut_s6_tip": "Kuxtal +1.",
    "tut_s7": "7/8: Bomb tu k'ahano'ob.",
    "tut_s7_tip": "Bomb ch'aj tu k'íiw.",
    "tut_s8": "8/8: Ch'aj yaak (k'ay).",
    "tut_s8_tip": "Ch'aj tuláakal ju'un.",
    "tut_done": "K'exp ts'o'ok. K'áat k'ay.",
    "tut_done_tip": "Menú: Ch'a'aj.",
}

UI_STRINGS: dict[str, dict[str, str]] = {
    LANG_RU: _RU_UI,
    LANG_OCS: _OCS_UI,
    LANG_MAYA: _MAYA_UI,
}


def tr(lang: str, key: str, **kwargs: object) -> str:
    table = UI_STRINGS.get(lang) or UI_STRINGS[LANG_RU]
    s = table.get(key) or UI_STRINGS[LANG_RU].get(key) or key
    if kwargs:
        return s.format(**kwargs)
    return s


STATS_FILE = _data_dir() / "stats.json"
MAX_GAME_HISTORY = 200


def load_bug_type_sprites() -> dict[str, pygame.Surface | None]:
    out: dict[str, pygame.Surface | None] = {k: None for k in BUG_IMAGE_FILES}
    for btype, path in BUG_IMAGE_FILES.items():
        if not path.exists():
            continue
        try:
            raw = pygame.image.load(str(path)).convert_alpha()
            d = 2 * BUG_RADIUS_BY_TYPE[btype]
            iw, ih = raw.get_size()
            type_scale = BUG_SPRITE_TYPE_SCALE.get(btype, 1.0)
            scale = d / max(iw, ih) * BUG_SPRITE_SCALE * type_scale
            nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
            out[btype] = pygame.transform.smoothscale(raw, (nw, nh))
        except pygame.error:
            pass
    return out


_BUG_PROCEDURAL_COLORS: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {
    "normal": ((135, 65, 35), (110, 40, 20)),
    "fast": ((170, 60, 30), (140, 45, 20)),
    "tank": ((90, 70, 45), (65, 50, 35)),
    "zigzag": ((120, 55, 95), (95, 40, 75)),
}


@dataclass
class Bug:

    position: pygame.Vector2
    velocity: pygame.Vector2
    radius: int = 14
    bug_type: str = "normal"
    health: int = 1
    reward: int = SCORE_PER_BUG
    base_speed: float = 0.0
    direction: pygame.Vector2 | None = None
    spawn_origin: pygame.Vector2 | None = None
    forward_progress: float = 0.0
    travel_time: float = 0.0
    zigzag_amplitude: float = 0.0
    zigzag_frequency: float = 0.0

    def update(self, dt: float, speed_factor: float = 1.0) -> None:
        if self.bug_type == "zigzag" and self.direction is not None and self.spawn_origin is not None:
            self.travel_time += dt * speed_factor
            self.forward_progress += self.base_speed * dt * speed_factor
            perpendicular = pygame.Vector2(-self.direction.y, self.direction.x)
            wave_offset = math.sin(self.travel_time * self.zigzag_frequency) * self.zigzag_amplitude
            self.position = self.spawn_origin + self.direction * self.forward_progress + perpendicular * wave_offset
            return
        self.position += self.velocity * dt * speed_factor

    def facing_vector(self) -> pygame.Vector2:
        if self.bug_type == "zigzag" and self.direction is not None:
            return pygame.Vector2(self.direction)
        if self.velocity.length_squared() > 1e-6:
            return self.velocity.normalize()
        to_c = CENTER - self.position
        if to_c.length_squared() > 1e-6:
            return to_c.normalize()
        return pygame.Vector2(1, 0)

    def draw(self, surface: pygame.Surface, bug_sprites: dict[str, pygame.Surface | None] | None = None) -> None:
        x, y = int(self.position.x), int(self.position.y)
        sprite = None if bug_sprites is None else bug_sprites.get(self.bug_type)
        if sprite is not None:
            fv = self.facing_vector()
            angle_deg = -math.degrees(math.atan2(fv.y, fv.x)) + BUG_SPRITE_ANGLE_OFFSET
            rotated = pygame.transform.rotate(sprite, angle_deg)
            rect = rotated.get_rect(center=(x, y))
            surface.blit(rotated, rect.topleft)
            if self.bug_type == "tank" and self.health > 1:
                dot_y = y - max(self.radius, rotated.get_height() // 2) - 10
                pygame.draw.circle(surface, (230, 230, 210), (x, dot_y), 6)
            return
        shell_color, core_color = _BUG_PROCEDURAL_COLORS.get(
            self.bug_type, _BUG_PROCEDURAL_COLORS["normal"]
        )
        pygame.draw.circle(surface, shell_color, (x, y), self.radius)
        pygame.draw.circle(surface, core_color, (x, y), self.radius - 4)
        pygame.draw.line(surface, (60, 25, 10), (x - 10, y - 6), (x - 18, y - 14), 2)
        pygame.draw.line(surface, (60, 25, 10), (x + 10, y - 6), (x + 18, y - 14), 2)
        pygame.draw.line(surface, (60, 25, 10), (x - 10, y + 6), (x - 18, y + 14), 2)
        pygame.draw.line(surface, (60, 25, 10), (x + 10, y + 6), (x + 18, y + 14), 2)
        if self.bug_type == "tank" and self.health > 1:
            pygame.draw.circle(surface, (230, 230, 210), (x, y - self.radius - 8), 4)

    def contains(self, point: tuple[int, int]) -> bool:
        px, py = point
        return math.hypot(px - self.position.x, py - self.position.y) <= self.radius

    def reached_center(self, center_radius: int) -> bool:
        return self.position.distance_to(CENTER) <= center_radius


def random_edge_spawn() -> pygame.Vector2:
    edge = random.choice(["top", "bottom", "left", "right"])
    if edge == "top":
        return pygame.Vector2(random.randint(0, WIDTH), -20)
    if edge == "bottom":
        return pygame.Vector2(random.randint(0, WIDTH), HEIGHT + 20)
    if edge == "left":
        return pygame.Vector2(-20, random.randint(0, HEIGHT))
    return pygame.Vector2(WIDTH + 20, random.randint(0, HEIGHT))


def make_bug(speed: float) -> Bug:
    spawn = random_edge_spawn()
    direction = (CENTER - spawn).normalize()
    bug_type = random.choices(
        ["normal", "fast", "tank", "zigzag"],
        weights=[58, 19, 15, 8],
        k=1,
    )[0]
    if bug_type == "fast":
        bug_speed = speed * 1.45
        return Bug(position=spawn, velocity=direction * bug_speed, bug_type="fast", radius=12, reward=12)
    if bug_type == "tank":
        bug_speed = speed * 0.72
        return Bug(position=spawn, velocity=direction * bug_speed, bug_type="tank", radius=17, health=2, reward=20)
    if bug_type == "zigzag":
        bug_speed = speed * 0.95
        return Bug(
            position=spawn.copy(),
            velocity=direction * bug_speed,
            bug_type="zigzag",
            radius=13,
            reward=14,
            base_speed=bug_speed,
            direction=direction,
            spawn_origin=spawn.copy(),
            zigzag_amplitude=30,
            zigzag_frequency=5.0,
        )
    velocity = direction * speed
    return Bug(position=spawn, velocity=velocity, bug_type="normal", reward=SCORE_PER_BUG)


@dataclass(frozen=True)
class BonusShelfIcons:

    freeze: pygame.Surface | None
    bomb: pygame.Surface | None
    life_has: pygame.Surface | None
    life_empty: pygame.Surface | None


def scale_surface_to_max_box(src: pygame.Surface, max_w: int, max_h: int) -> pygame.Surface:
    iw, ih = src.get_width(), src.get_height()
    if iw < 1 or ih < 1:
        return src
    s = min(max_w / iw, max_h / ih)
    nw, nh = max(1, int(iw * s)), max(1, int(ih * s))
    return pygame.transform.smoothscale(src, (nw, nh))


def load_bonus_shelf_icons(max_w: int, max_h: int) -> BonusShelfIcons:
    def _one(path: Path) -> pygame.Surface | None:
        if not path.exists():
            return None
        try:
            raw = pygame.image.load(str(path)).convert_alpha()
            return scale_surface_to_max_box(raw, max_w, max_h)
        except pygame.error:
            return None

    return BonusShelfIcons(
        freeze=_one(BONUS_SHELF_FREEZE_FILE),
        bomb=_one(BONUS_SHELF_BOMB_FILE),
        life_has=_one(BONUS_SHELF_LIFE_YES_FILE),
        life_empty=_one(BONUS_SHELF_LIFE_NO_FILE),
    )


@dataclass
class Bonus:
    position: pygame.Vector2
    bonus_type: str
    radius: int = 16
    ttl: float = 9.0

    def update(self, dt: float) -> None:
        self.ttl -= dt

    def draw(self, surface: pygame.Surface) -> None:
        x, y = int(self.position.x), int(self.position.y)
        if self.bonus_type == "freeze":
            fill = (90, 180, 255)
            text = "F"
        elif self.bonus_type == "bomb":
            fill = (235, 90, 60)
            text = "B"
        else:
            fill = (120, 220, 110)
            text = "+"
        pygame.draw.circle(surface, fill, (x, y), self.radius)
        pygame.draw.circle(surface, (35, 55, 35), (x, y), self.radius, 2)
        font = pygame.font.SysFont("arial", 20, bold=True)
        label = font.render(text, True, (20, 20, 20))
        surface.blit(label, label.get_rect(center=(x, y)))

    def contains(self, point: tuple[int, int]) -> bool:
        px, py = point
        return math.hypot(px - self.position.x, py - self.position.y) <= self.radius


def draw_bonus_token(
    surface: pygame.Surface,
    bonus_type: str,
    center: tuple[int, int],
    font: pygame.font.Font,
    radius: int = 16,
    *,
    shelf_icons: BonusShelfIcons | None = None,
    shelf_has_stock: bool = True,
) -> None:
    x, y = center
    if shelf_icons is not None:
        img: pygame.Surface | None = None
        if bonus_type == "freeze" and shelf_icons.freeze is not None:
            img = shelf_icons.freeze
        elif bonus_type == "bomb" and shelf_icons.bomb is not None:
            img = shelf_icons.bomb
        elif bonus_type == "life":
            if shelf_has_stock and shelf_icons.life_has is not None:
                img = shelf_icons.life_has
            elif not shelf_has_stock and shelf_icons.life_empty is not None:
                img = shelf_icons.life_empty
        if img is not None:
            surface.blit(img, img.get_rect(center=(x, y)).topleft)
            return
    if bonus_type == "freeze":
        fill = (90, 180, 255)
        text = "F"
    elif bonus_type == "bomb":
        fill = (235, 90, 60)
        text = "B"
    else:
        fill = (120, 220, 110)
        text = "+"
    pygame.draw.circle(surface, fill, (x, y), radius)
    pygame.draw.circle(surface, (35, 55, 35), (x, y), radius, 2)
    label = font.render(text, True, (20, 20, 20))
    surface.blit(label, label.get_rect(center=(x, y)))


def spawn_bonus() -> Bonus:
    bonus_type = random.choices(["freeze", "bomb", "life"], weights=[45, 40, 15], k=1)[0]
    pos = pygame.Vector2(
        random.randint(80, WIDTH - 80),
        random.randint(BONUS_FIELD_MIN_Y, HEIGHT - 90),
    )
    if pos.distance_to(CENTER) < 90:
        pos += pygame.Vector2(110, 0)
    return Bonus(position=pos, bonus_type=bonus_type)


def bug_count_for_wave(wave_number: int) -> int:
    if wave_number <= len(WAVE_COUNTS):
        return WAVE_COUNTS[wave_number - 1]
    return WAVE_COUNTS[-1] + (wave_number - len(WAVE_COUNTS)) * 2


def load_stats() -> dict[str, object]:
    default_stats = {
        "games_played": 0,
        "best_score": 0,
        "total_score": 0,
        "total_kills": 0,
        "total_reached_center": 0,
        "game_history": [],
    }
    if not STATS_FILE.exists():
        return default_stats

    try:
        data = json.loads(STATS_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return default_stats

    for key, value in default_stats.items():
        if key == "game_history":
            continue
        if not isinstance(data.get(key), int):
            data[key] = value
    if not isinstance(data.get("game_history"), list):
        data["game_history"] = []
    return data


def save_stats(stats: dict[str, object]) -> None:
    STATS_FILE.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")


def draw_button(
    surface: pygame.Surface,
    rect: pygame.Rect,
    text: str,
    font: pygame.font.Font,
    mouse_pos: tuple[int, int],
    *,
    text_color: tuple[int, int, int] = (20, 35, 20),
) -> None:
    hovered = rect.collidepoint(mouse_pos)
    fill = (230, 235, 205) if hovered else (210, 220, 185)
    border = (70, 90, 50)
    pygame.draw.rect(surface, fill, rect, border_radius=10)
    pygame.draw.rect(surface, border, rect, width=2, border_radius=10)
    label = font.render(text, True, text_color)
    surface.blit(label, label.get_rect(center=rect.center))


def blit_game_hud_line(
    surface: pygame.Surface,
    font: pygame.font.Font,
    text: str,
    topleft: tuple[int, int],
    text_color: tuple[int, int, int] = GAME_HUD_TEXT,
    outline_color: tuple[int, int, int] = GAME_HUD_OUTLINE,
) -> None:
    x, y = topleft
    outline_surf = font.render(text, True, outline_color)
    for ox, oy in _HUD_OUTLINE_OFFSETS:
        surface.blit(outline_surf, (x + ox, y + oy))
    surface.blit(font.render(text, True, text_color), (x, y))


def draw_bush(
    surface: pygame.Surface, center_radius: int, bush_image: pygame.Surface | None = None
) -> None:
    if bush_image is not None:
        rect = bush_image.get_rect(center=(int(CENTER.x), int(CENTER.y)))
        surface.blit(bush_image, rect.topleft)
        return
    pygame.draw.circle(surface, (84, 139, 49), (int(CENTER.x), int(CENTER.y)), center_radius)
    pygame.draw.circle(surface, (65, 109, 38), (int(CENTER.x), int(CENTER.y)), center_radius, 4)
    pygame.draw.circle(surface, (60, 130, 60), (int(CENTER.x - 18), int(CENTER.y - 18)), 16)
    pygame.draw.circle(surface, (60, 130, 60), (int(CENTER.x + 12), int(CENTER.y - 20)), 14)
    pygame.draw.circle(surface, (60, 130, 60), (int(CENTER.x), int(CENTER.y + 8)), 15)


def draw_tutorial_arrow(
    surface: pygame.Surface,
    start: tuple[int, int],
    end: tuple[int, int] | pygame.Vector2,
    color: tuple[int, int, int] = (248, 236, 140),
) -> None:
    start_vec = pygame.Vector2(start[0], start[1])
    end_vec = pygame.Vector2(end[0], end[1]) if isinstance(end, tuple) else end
    delta = end_vec - start_vec
    if delta.length_squared() < 1:
        return
    direction = delta.normalize()
    tip = end_vec
    base = tip - direction * 16
    perpendicular = pygame.Vector2(-direction.y, direction.x) * 7
    pygame.draw.line(surface, color, start_vec, base, 4)
    pygame.draw.polygon(surface, color, [tip, base + perpendicular, base - perpendicular])


def poison_jar_square_rect(container: pygame.Rect) -> pygame.Rect:
    side = min(container.width, container.height)
    image_rect = pygame.Rect(0, 0, side, side)
    image_rect.center = container.center
    return image_rect


def scale_surface_graphics_quality(src: pygame.Surface, out_size: tuple[int, int], quality: int) -> pygame.Surface:
    ow, oh = out_size
    if quality <= 0:
        return pygame.transform.smoothscale(src, (ow, oh))
    shrink = max(0.06, 1.0 - 0.117 * quality)
    iw = max(16, int(ow * shrink))
    ih = max(16, int(oh * shrink))
    if quality <= 3:
        mid = pygame.transform.smoothscale(src, (iw, ih))
    else:
        mid = pygame.transform.scale(src, (iw, ih))
    if quality <= 5:
        return pygame.transform.smoothscale(mid, (ow, oh))
    return pygame.transform.scale(mid, (ow, oh))


def draw_poison_button(
    surface: pygame.Surface,
    rect: pygame.Rect,
    uses_left: int,
    font: pygame.font.Font,
    mouse_pos: tuple[int, int],
    poison_image: pygame.Surface | None = None,
    poison_empty_image: pygame.Surface | None = None,
) -> None:
    hovered = rect.collidepoint(mouse_pos) and uses_left > 0
    shown_image = poison_image if uses_left > 0 else poison_empty_image
    if shown_image is not None:
        image_rect = poison_jar_square_rect(rect)
        scaled = pygame.transform.smoothscale(shown_image, image_rect.size)
        surface.blit(scaled, image_rect.topleft)
        if uses_left <= 0 and poison_empty_image is None:
            disabled = scaled.copy()
            disabled.fill((90, 90, 90, 190), special_flags=pygame.BLEND_RGBA_MULT)
            surface.blit(disabled, image_rect.topleft)
        count_label = font.render(f"x{uses_left}", True, (255, 255, 255))
        surface.blit(count_label, (image_rect.right - 24, image_rect.y + 4))
        return

    if uses_left > 0:
        fill = (188, 234, 168) if hovered else (170, 220, 150)
        text = f"ЯД x{uses_left}"
        text_color = (22, 45, 22)
    else:
        fill = (175, 175, 175)
        text = "ЯД x0"
        text_color = (70, 70, 70)
    pygame.draw.rect(surface, fill, rect, border_radius=9)
    pygame.draw.rect(surface, (65, 85, 50), rect, width=2, border_radius=9)
    label = font.render(text, True, text_color)
    surface.blit(label, label.get_rect(center=rect.center))


def poison_contains_point(
    poison_image: pygame.Surface | None,
    rect: pygame.Rect,
    point: tuple[int, int],
) -> bool:
    if poison_image is None:
        return rect.collidepoint(point)
    image_rect = poison_jar_square_rect(rect)
    if not image_rect.collidepoint(point):
        return False
    scaled = pygame.transform.smoothscale(poison_image, image_rect.size)
    local_x = point[0] - image_rect.x
    local_y = point[1] - image_rect.y
    return scaled.get_at((local_x, local_y)).a > 10


def try_load_image_scaled_rgb(path: Path, size: tuple[int, int]) -> pygame.Surface | None:
    if not path.exists():
        return None
    try:
        raw = pygame.image.load(str(path)).convert()
        return pygame.transform.smoothscale(raw, size)
    except pygame.error:
        return None


def try_load_image_rgba(path: Path) -> pygame.Surface | None:
    if not path.exists():
        return None
    try:
        return pygame.image.load(str(path)).convert_alpha()
    except pygame.error:
        return None


def load_bush_sprite(center_radius: int) -> pygame.Surface | None:
    if not BUSH_IMAGE_FILE.exists():
        return None
    try:
        raw = pygame.image.load(str(BUSH_IMAGE_FILE)).convert_alpha()
        iw, ih = raw.get_size()
        max_dim = max(center_radius * 5, 160)
        scale = min(max_dim / max(iw, ih), 3.0) * BUSH_SPRITE_SCALE_FACTOR
        nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
        return pygame.transform.smoothscale(raw, (nw, nh))
    except pygame.error:
        return None


def blit_dark_overlay(surface: pygame.Surface, alpha: int) -> None:
    overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, alpha))
    surface.blit(overlay, (0, 0))


def game_loop() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Кейс 4: Защита от вредителей")
    clock = pygame.time.Clock()
    center_radius = CENTER_CATCH_RADIUS

    menu_bg_full = try_load_image_scaled_rgb(BACKGROUND_IMAGE_FILE, (WIDTH, HEIGHT))
    game_field_bg = try_load_image_scaled_rgb(FIELD_IMAGE_FILE, (WIDTH, HEIGHT))
    plain_bg = try_load_image_scaled_rgb(PLAIN_BG_IMAGE_FILE, (WIDTH, HEIGHT))
    bush_sprite = load_bush_sprite(center_radius)
    settings_meme_raw = try_load_image_rgba(SETTINGS_MEME_IMAGE_FILE)

    font = pygame.font.SysFont("arial", 24)
    big_font = pygame.font.SysFont("arial", 42, bold=True)
    small_font = pygame.font.SysFont("arial", 18)
    menu_font = pygame.font.SysFont("arial", 30, bold=True)
    menu_play_font = pygame.font.SysFont("arial", 36, bold=True)
    menu_secondary_font = pygame.font.SysFont("arial", 25, bold=True)
    poison_image = try_load_image_rgba(POISON_IMAGE_FILE)
    poison_empty_image = try_load_image_rgba(POISON_EMPTY_IMAGE_FILE)

    bug_sprites = load_bug_type_sprites()
    bonus_shelf_icons = load_bonus_shelf_icons(BONUS_SHELF_ICON_MAX_W, BONUS_SHELF_ICON_MAX_H)

    stats = load_stats()
    frame_buf = pygame.Surface((WIDTH, HEIGHT))

    running = True
    mode = "menu"

    lives = INITIAL_LIVES
    score = 0
    wave_number = 0
    killed_in_run = 0
    reached_center_in_run = 0
    run_time_seconds = 0.0
    bugs: list[Bug] = []
    bonuses: list[Bonus] = []
    elapsed_since_wave = WAVE_INTERVAL_SECONDS
    game_over = False
    run_won = False
    run_saved = False
    freeze_timer = 0.0
    bonus_spawn_timer = random.uniform(8.0, 13.0)
    bonus_inventory: dict[str, int] = {"freeze": 0, "bomb": 0, "life": 0}
    poison_uses = 1
    drag_bonus_type: str | None = None
    drag_bonus_pos = (0, 0)
    game_quit_confirm_open = False

    start_button = pygame.Rect(WIDTH // 2 - 130, 200, 260, 60)
    tutorial_button = pygame.Rect(WIDTH // 2 - 112, 268, 224, 52)
    stats_button = pygame.Rect(WIDTH // 2 - 112, 330, 224, 52)
    settings_menu_button = pygame.Rect(WIDTH // 2 - 112, 392, 224, 52)
    exit_button = pygame.Rect(WIDTH // 2 - 112, 454, 224, 52)
    back_button = pygame.Rect(WIDTH // 2 - 150, BACK_BUTTON_Y, 300, 48)
    game_over_restart_button = pygame.Rect(WIDTH // 2 - 155, HEIGHT // 2 + 70, 145, 50)
    game_over_menu_button = pygame.Rect(WIDTH // 2 + 10, HEIGHT // 2 + 70, 145, 50)
    game_quit_confirm_yes_rect = pygame.Rect(WIDTH // 2 - 155, HEIGHT // 2 + 25, 145, 50)
    game_quit_confirm_no_rect = pygame.Rect(WIDTH // 2 + 10, HEIGHT // 2 + 25, 145, 50)
    tutorial_start_button = pygame.Rect(WIDTH // 2 - 170, 464, 340, 55)
    bonus_shelf_rect = pygame.Rect(260, UI_SHELF_TOP, 320, 54)
    poison_button_rect = pygame.Rect(POISON_BUTTON_X, POISON_BUTTON_Y, 120, 120)
    bonus_slot_rects = {
        "freeze": pygame.Rect(278, UI_SLOT_Y, BONUS_SLOT_CELL_W, BONUS_SLOT_CELL_H),
        "bomb": pygame.Rect(376, UI_SLOT_Y, BONUS_SLOT_CELL_W, BONUS_SLOT_CELL_H),
        "life": pygame.Rect(474, UI_SLOT_Y, BONUS_SLOT_CELL_W, BONUS_SLOT_CELL_H),
    }

    tutorial_lives = 3
    tutorial_score = 0
    tutorial_step = 0
    tutorial_timer = 0.0
    tutorial_freeze_timer = 0.0
    tutorial_bugs: list[Bug] = []
    tutorial_bonuses: list[Bonus] = []
    tutorial_bonus_inventory: dict[str, int] = {"freeze": 0, "bomb": 0, "life": 0}
    tutorial_drag_bonus_type: str | None = None
    tutorial_drag_bonus_pos = (0, 0)
    tutorial_poison_uses = 0
    tutorial_spawned_wave = False
    stats_scroll = 0
    stats_list_rect = pygame.Rect(40, 340, 720, 120)
    history_line_height = 32

    ui_lang = LANG_RU
    settings_sound_on = True
    settings_tutorial_hints = True
    graphics_quality = 0
    graphics_slider_dragging = False
    settings_lang_dropdown_open = False
    settings_lang_trigger_rect = pygame.Rect(
        40, SETTINGS_LANG_TRIGGER_Y, WIDTH - 80, SETTINGS_LANG_TRIGGER_H
    )
    settings_graphics_track = pygame.Rect(80, SETTINGS_GFX_TRACK_Y, WIDTH - 160, 22)
    settings_sound_rect = pygame.Rect(WIDTH // 2 - 160, SETTINGS_SOUND_Y, 320, 40)
    settings_hints_rect = pygame.Rect(WIDTH // 2 - 180, SETTINGS_HINTS_Y, 360, 40)

    def graphics_quality_from_mouse_x(x: int) -> int:
        tr = settings_graphics_track
        t = (x - tr.x) / max(1, tr.w - 1)
        t = max(0.0, min(1.0, t))
        return int(round(t * GRAPHICS_QUALITY_MAX))

    def settings_lang_popup_rows() -> list[tuple[str, pygame.Rect]]:
        y = settings_lang_trigger_rect.bottom + 4
        w = settings_lang_trigger_rect.w
        x = settings_lang_trigger_rect.x
        h = 36
        return [
            (LANG_RU, pygame.Rect(x, y, w, h)),
            (LANG_OCS, pygame.Rect(x, y + h, w, h)),
            (LANG_MAYA, pygame.Rect(x, y + 2 * h, w, h)),
        ]

    def reset_run() -> None:
        nonlocal lives, score, wave_number, killed_in_run, reached_center_in_run, run_time_seconds
        nonlocal bugs, bonuses, elapsed_since_wave, game_over, run_won, run_saved, freeze_timer, bonus_spawn_timer
        nonlocal bonus_inventory, poison_uses, drag_bonus_type, game_quit_confirm_open
        lives = INITIAL_LIVES
        score = 0
        wave_number = 0
        killed_in_run = 0
        reached_center_in_run = 0
        run_time_seconds = 0.0
        bugs = []
        bonuses = []
        elapsed_since_wave = WAVE_INTERVAL_SECONDS
        game_over = False
        run_won = False
        run_saved = False
        freeze_timer = 0.0
        bonus_spawn_timer = random.uniform(8.0, 13.0)
        bonus_inventory = {"freeze": 0, "bomb": 0, "life": 0}
        poison_uses = 1
        drag_bonus_type = None
        game_quit_confirm_open = False

    def finalize_run_stats() -> None:
        nonlocal run_saved
        if run_saved:
            return
        stats["games_played"] = int(stats["games_played"]) + 1
        stats["best_score"] = max(int(stats["best_score"]), score)
        stats["total_score"] = int(stats["total_score"]) + score
        stats["total_kills"] = int(stats["total_kills"]) + killed_in_run
        stats["total_reached_center"] = int(stats["total_reached_center"]) + reached_center_in_run
        history = stats["game_history"]
        if not isinstance(history, list):
            history = []
        history.append(
            {
                "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
                "score": score,
                "kills": killed_in_run,
                "reached": reached_center_in_run,
                "wave": max(1, wave_number),
                "duration": int(run_time_seconds),
                "won": run_won,
            }
        )
        stats["game_history"] = history[-MAX_GAME_HISTORY:]
        save_stats(stats)
        run_saved = True

    def reset_tutorial() -> None:
        nonlocal tutorial_lives, tutorial_score, tutorial_step, tutorial_timer, tutorial_freeze_timer
        nonlocal tutorial_bugs, tutorial_bonuses, tutorial_spawned_wave
        nonlocal tutorial_bonus_inventory, tutorial_drag_bonus_type, tutorial_poison_uses
        tutorial_lives = 3
        tutorial_score = 0
        tutorial_step = 0
        tutorial_timer = 0.0
        tutorial_freeze_timer = 0.0
        tutorial_bugs = []
        tutorial_bonuses = []
        tutorial_bonus_inventory = {"freeze": 0, "bomb": 0, "life": 0}
        tutorial_drag_bonus_type = None
        tutorial_poison_uses = 0
        tutorial_spawned_wave = False

    while running:
        dt = clock.tick(FPS) / 1000.0
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and mode == "settings":
                graphics_slider_dragging = False
            elif event.type == pygame.MOUSEMOTION and mode == "settings" and graphics_slider_dragging:
                nq = graphics_quality_from_mouse_x(event.pos[0])
                if nq != graphics_quality:
                    graphics_quality = nq

            elif mode == "menu":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if start_button.collidepoint(event.pos):
                        reset_run()
                        mode = "game"
                    elif tutorial_button.collidepoint(event.pos):
                        reset_tutorial()
                        mode = "tutorial"
                    elif stats_button.collidepoint(event.pos):
                        mode = "stats"
                    elif settings_menu_button.collidepoint(event.pos):
                        mode = "settings"
                    elif exit_button.collidepoint(event.pos):
                        running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        reset_run()
                        mode = "game"
                    elif event.key == pygame.K_2:
                        mode = "tutorial"
                    elif event.key == pygame.K_3:
                        mode = "stats"
                    elif event.key in (pygame.K_4, pygame.K_ESCAPE):
                        running = False

            elif mode == "tutorial":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if back_button.collidepoint(event.pos):
                        mode = "menu"
                    elif tutorial_step == 0 and tutorial_start_button.collidepoint(event.pos):
                        tutorial_step = 1
                        spawn = pygame.Vector2(90, TUTORIAL_TOP_SPAWN_Y)
                        direction = (CENTER - spawn).normalize()
                        tutorial_bugs = [Bug(position=spawn, velocity=direction * 65, bug_type="fast", radius=12, reward=12)]
                    else:
                        click_pos = event.pos
                        if tutorial_poison_uses > 0 and poison_contains_point(
                            poison_image, poison_button_rect, click_pos
                        ):
                            for bug in tutorial_bugs:
                                tutorial_score += bug.reward
                            tutorial_bugs = []
                            tutorial_poison_uses = 0
                            if tutorial_step == 8:
                                tutorial_step = 9
                            continue
                        started_drag = False
                        for bonus_type, slot_rect in bonus_slot_rects.items():
                            if slot_rect.collidepoint(click_pos) and tutorial_bonus_inventory.get(bonus_type, 0) > 0:
                                tutorial_drag_bonus_type = bonus_type
                                tutorial_drag_bonus_pos = click_pos
                                started_drag = True
                                break
                        if started_drag:
                            continue
                        clicked_bonus = False
                        for i in range(len(tutorial_bonuses) - 1, -1, -1):
                            if tutorial_bonuses[i].contains(event.pos):
                                bonus = tutorial_bonuses.pop(i)
                                if bonus.bonus_type == "bomb":
                                    survivors: list[Bug] = []
                                    for bug in tutorial_bugs:
                                        if bug.position.distance_to(bonus.position) <= BOMB_RADIUS:
                                            tutorial_score += bug.reward
                                        else:
                                            survivors.append(bug)
                                    tutorial_bugs = survivors
                                elif bonus.bonus_type == "freeze":
                                    tutorial_freeze_timer = FREEZE_DURATION_SECONDS
                                    tutorial_lives = max(0, tutorial_lives - 1)
                                elif bonus.bonus_type == "life":
                                    tutorial_lives += 1
                                clicked_bonus = True
                                break
                        if clicked_bonus:
                            continue
                        for i in range(len(tutorial_bugs) - 1, -1, -1):
                            if tutorial_bugs[i].contains(event.pos):
                                tutorial_bugs[i].health -= 1
                                if tutorial_bugs[i].health <= 0:
                                    tutorial_score += tutorial_bugs[i].reward
                                    tutorial_bugs.pop(i)
                                if tutorial_step == 1:
                                    tutorial_step = 2
                                    spawn = pygame.Vector2(740, TUTORIAL_TOP_SPAWN_Y)
                                    direction = (CENTER - spawn).normalize()
                                    tutorial_bugs = [Bug(position=spawn, velocity=direction * 42, bug_type="normal")]
                                elif tutorial_step == 2:
                                    spawn = pygame.Vector2(740, TUTORIAL_TOP_SPAWN_Y)
                                    direction = (CENTER - spawn).normalize()
                                    tutorial_bugs = [Bug(position=spawn, velocity=direction * 42, bug_type="normal")]
                                elif tutorial_step == 3:
                                    if not tutorial_bugs:
                                        tutorial_step = 4
                                        spawn = pygame.Vector2(80, 320)
                                        direction = (CENTER - spawn).normalize()
                                        tutorial_bugs = [
                                            Bug(
                                                position=spawn.copy(),
                                                velocity=direction * 54,
                                                bug_type="zigzag",
                                                radius=13,
                                                reward=14,
                                                base_speed=54,
                                                direction=direction,
                                                spawn_origin=spawn.copy(),
                                                zigzag_amplitude=30,
                                                zigzag_frequency=5.0,
                                            )
                                        ]
                                elif tutorial_step == 4:
                                    if not tutorial_bugs:
                                        tutorial_step = 5
                                        tutorial_bonus_inventory["freeze"] = 1
                                        spawn = pygame.Vector2(710, TUTORIAL_CENTER_SPAWN_Y)
                                        direction = (CENTER - spawn).normalize()
                                        tutorial_bugs = [Bug(position=spawn, velocity=direction * 45, bug_type="normal")]
                                break
                elif event.type == pygame.MOUSEMOTION and tutorial_drag_bonus_type is not None:
                    tutorial_drag_bonus_pos = event.pos
                elif (
                    event.type == pygame.MOUSEBUTTONUP
                    and event.button == 1
                    and tutorial_drag_bonus_type is not None
                    and tutorial_step > 0
                ):
                    drop_pos = event.pos
                    if (
                        not bonus_shelf_rect.collidepoint(drop_pos)
                        and tutorial_bonus_inventory.get(tutorial_drag_bonus_type, 0) > 0
                    ):
                        if tutorial_drag_bonus_type == "freeze":
                            tutorial_freeze_timer = FREEZE_DURATION_SECONDS
                            tutorial_lives = max(0, tutorial_lives - 1)
                            if tutorial_step == 5:
                                tutorial_step = 6
                                tutorial_bonus_inventory["life"] += 1
                        elif tutorial_drag_bonus_type == "bomb":
                            survivors: list[Bug] = []
                            bomb_center = pygame.Vector2(drop_pos[0], drop_pos[1])
                            for bug in tutorial_bugs:
                                if bug.position.distance_to(bomb_center) <= BOMB_RADIUS:
                                    tutorial_score += bug.reward
                                else:
                                    survivors.append(bug)
                            tutorial_bugs = survivors
                            if tutorial_step == 7:
                                tutorial_step = 8
                                tutorial_poison_uses = 1
                                if not tutorial_bugs:
                                    for shift in (-90, 0, 90):
                                        spawn = pygame.Vector2(WIDTH // 2 + shift, TUTORIAL_LOW_ROW_Y)
                                        direction = (CENTER - spawn).normalize()
                                        tutorial_bugs.append(
                                            Bug(position=spawn, velocity=direction * 38, bug_type="normal")
                                        )
                        elif tutorial_drag_bonus_type == "life":
                            tutorial_lives += 1
                            if tutorial_step == 6:
                                tutorial_step = 7
                                tutorial_bonus_inventory["bomb"] += 1
                                tutorial_bugs = []
                                for shift in (-70, 0, 70):
                                    spawn = pygame.Vector2(WIDTH // 2 + shift, TUTORIAL_CENTER_SPAWN_Y)
                                    direction = (CENTER - spawn).normalize()
                                    tutorial_bugs.append(Bug(position=spawn, velocity=direction * 35, bug_type="normal"))
                        tutorial_bonus_inventory[tutorial_drag_bonus_type] -= 1
                    tutorial_drag_bonus_type = None
                elif event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    mode = "menu"

            elif mode == "stats":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and back_button.collidepoint(event.pos):
                    mode = "menu"
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (4, 5):
                    history = stats.get("game_history", [])
                    if not isinstance(history, list):
                        history = []
                    visible_rows = max(1, stats_list_rect.height // history_line_height)
                    max_scroll = max(0, len(history) - visible_rows)
                    if event.button == 4:
                        stats_scroll = max(0, stats_scroll - 1)
                    else:
                        stats_scroll = min(max_scroll, stats_scroll + 1)
                elif event.type == pygame.MOUSEWHEEL:
                    history = stats.get("game_history", [])
                    if not isinstance(history, list):
                        history = []
                    visible_rows = max(1, stats_list_rect.height // history_line_height)
                    max_scroll = max(0, len(history) - visible_rows)
                    if event.y > 0:
                        stats_scroll = max(0, stats_scroll - event.y)
                    elif event.y < 0:
                        stats_scroll = min(max_scroll, stats_scroll + abs(event.y))
                elif event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    mode = "menu"

            elif mode == "settings":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    pos = event.pos
                    if back_button.collidepoint(pos):
                        settings_lang_dropdown_open = False
                        graphics_slider_dragging = False
                        mode = "menu"
                    elif settings_graphics_track.inflate(0, 12).collidepoint(pos):
                        settings_lang_dropdown_open = False
                        graphics_slider_dragging = True
                        nq = graphics_quality_from_mouse_x(pos[0])
                        if nq != graphics_quality:
                            graphics_quality = nq
                    elif settings_sound_rect.collidepoint(pos):
                        settings_lang_dropdown_open = False
                        settings_sound_on = not settings_sound_on
                    elif settings_hints_rect.collidepoint(pos):
                        settings_lang_dropdown_open = False
                        settings_tutorial_hints = not settings_tutorial_hints
                    elif settings_lang_trigger_rect.collidepoint(pos):
                        settings_lang_dropdown_open = not settings_lang_dropdown_open
                    elif settings_lang_dropdown_open:
                        picked = False
                        for code, opt_rect in settings_lang_popup_rows():
                            if opt_rect.collidepoint(pos):
                                ui_lang = code
                                settings_lang_dropdown_open = False
                                picked = True
                                break
                        if not picked:
                            settings_lang_dropdown_open = False
                elif event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    settings_lang_dropdown_open = False
                    graphics_slider_dragging = False
                    mode = "menu"

            elif mode == "game":
                if game_quit_confirm_open:
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        pos = event.pos
                        if game_quit_confirm_yes_rect.collidepoint(pos):
                            game_quit_confirm_open = False
                            mode = "menu"
                        elif game_quit_confirm_no_rect.collidepoint(pos):
                            game_quit_confirm_open = False
                    elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        game_quit_confirm_open = False
                    continue
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    click_pos = event.pos
                    if not game_over:
                        if poison_uses > 0 and poison_contains_point(
                            poison_image, poison_button_rect, click_pos
                        ):
                            for bug in bugs:
                                score += bug.reward
                                killed_in_run += 1
                            bugs = []
                            poison_uses = 0
                            continue
                        started_drag = False
                        for bonus_type, slot_rect in bonus_slot_rects.items():
                            if slot_rect.collidepoint(click_pos) and bonus_inventory.get(bonus_type, 0) > 0:
                                drag_bonus_type = bonus_type
                                drag_bonus_pos = click_pos
                                started_drag = True
                                break
                        if started_drag:
                            continue
                        clicked_something = False
                        for i in range(len(bugs) - 1, -1, -1):
                            if bugs[i].contains(click_pos):
                                bugs[i].health -= 1
                                if bugs[i].health <= 0:
                                    score += bugs[i].reward
                                    killed_in_run += 1
                                    bugs.pop(i)
                                clicked_something = True
                                break
                        if not clicked_something:
                            for i in range(len(bonuses) - 1, -1, -1):
                                if bonuses[i].contains(click_pos):
                                    picked_bonus = bonuses.pop(i)
                                    bonus_inventory[picked_bonus.bonus_type] = (
                                        bonus_inventory.get(picked_bonus.bonus_type, 0) + 1
                                    )
                                    break
                    elif game_over:
                        if game_over_restart_button.collidepoint(click_pos):
                            reset_run()
                        elif game_over_menu_button.collidepoint(click_pos):
                            mode = "menu"
                elif event.type == pygame.MOUSEMOTION and drag_bonus_type is not None:
                    drag_bonus_pos = event.pos
                elif (
                    event.type == pygame.MOUSEBUTTONUP
                    and event.button == 1
                    and drag_bonus_type is not None
                ):
                    drop_pos = event.pos
                    if (
                        not game_over
                        and not bonus_shelf_rect.collidepoint(drop_pos)
                        and bonus_inventory.get(drag_bonus_type, 0) > 0
                    ):
                        if drag_bonus_type == "freeze":
                            freeze_timer = FREEZE_DURATION_SECONDS
                            lives = max(0, lives - 1)
                        elif drag_bonus_type == "bomb":
                            survivors = []
                            bomb_center = pygame.Vector2(drop_pos[0], drop_pos[1])
                            for bug in bugs:
                                if bug.position.distance_to(bomb_center) <= BOMB_RADIUS:
                                    score += bug.reward
                                    killed_in_run += 1
                                else:
                                    survivors.append(bug)
                            bugs = survivors
                        elif drag_bonus_type == "life":
                            lives += 1
                        bonus_inventory[drag_bonus_type] -= 1
                    drag_bonus_type = None
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if game_over:
                            mode = "menu"
                        else:
                            drag_bonus_type = None
                            game_quit_confirm_open = True

        if mode == "game" and not game_over and not game_quit_confirm_open:
            run_time_seconds += dt
            freeze_timer = max(0.0, freeze_timer - dt)
            bonus_spawn_timer -= dt
            elapsed_since_wave += dt
            if elapsed_since_wave >= WAVE_INTERVAL_SECONDS and wave_number < MAX_WAVES:
                elapsed_since_wave -= WAVE_INTERVAL_SECONDS
                wave_number += 1
                speed = BASE_BUG_SPEED * (SPEED_BOOST_PER_WAVE ** (wave_number - 1))
                for _ in range(bug_count_for_wave(wave_number)):
                    bugs.append(make_bug(speed))
            if bonus_spawn_timer <= 0:
                bonus_spawn_timer = random.uniform(9.0, 14.0)
                if len(bonuses) < 2 and random.random() < 0.42:
                    bonuses.append(spawn_bonus())

            for bug in bugs:
                speed_factor = 0.0 if freeze_timer > 0 else 1.0
                bug.update(dt, speed_factor=speed_factor)
            for bonus in bonuses:
                bonus.update(dt)
            bonuses = [bonus for bonus in bonuses if bonus.ttl > 0]

            survivors: list[Bug] = []
            for bug in bugs:
                if bug.reached_center(center_radius):
                    lives -= 1
                    reached_center_in_run += 1
                else:
                    survivors.append(bug)
            bugs = survivors

            if lives <= 0:
                game_over = True
                run_won = False
                finalize_run_stats()
            elif wave_number >= MAX_WAVES and not bugs:
                game_over = True
                run_won = True
                finalize_run_stats()

        if mode == "tutorial":
            tutorial_timer += dt
            tutorial_freeze_timer = max(0.0, tutorial_freeze_timer - dt)
            for bug in tutorial_bugs:
                speed_factor = 0.0 if tutorial_freeze_timer > 0 else 1.0
                bug.update(dt, speed_factor=speed_factor)
            for bonus in tutorial_bonuses:
                bonus.update(dt)
            tutorial_bonuses = [bonus for bonus in tutorial_bonuses if bonus.ttl > 0]

            survivors: list[Bug] = []
            spawned_tank = False
            for bug in tutorial_bugs:
                if bug.reached_center(center_radius):
                    tutorial_lives = max(0, tutorial_lives - 1)
                    if tutorial_step == 1:
                        spawn = pygame.Vector2(90, TUTORIAL_TOP_SPAWN_Y)
                        direction = (CENTER - spawn).normalize()
                        tutorial_bugs = [
                            Bug(position=spawn, velocity=direction * 65, bug_type="fast", radius=12, reward=12)
                        ]
                        spawned_tank = True
                        break
                    if tutorial_step == 2:
                        tutorial_step = 3
                        tutorial_timer = 0.0
                        spawn = pygame.Vector2(100, TUTORIAL_TOP_SPAWN_Y)
                        direction = (CENTER - spawn).normalize()
                        tutorial_bugs = [
                            Bug(position=spawn, velocity=direction * 35, bug_type="tank", radius=17, health=2, reward=20)
                        ]
                        spawned_tank = True
                        break
                    elif tutorial_step == 3:
                        spawn = pygame.Vector2(100, TUTORIAL_TOP_SPAWN_Y)
                        direction = (CENTER - spawn).normalize()
                        tutorial_bugs = [
                            Bug(position=spawn, velocity=direction * 35, bug_type="tank", radius=17, health=2, reward=20)
                        ]
                        spawned_tank = True
                        break
                    elif tutorial_step == 4:
                        spawn = pygame.Vector2(80, 320)
                        direction = (CENTER - spawn).normalize()
                        tutorial_bugs = [
                            Bug(
                                position=spawn.copy(),
                                velocity=direction * 54,
                                bug_type="zigzag",
                                radius=13,
                                reward=14,
                                base_speed=54,
                                direction=direction,
                                spawn_origin=spawn.copy(),
                                zigzag_amplitude=30,
                                zigzag_frequency=5.0,
                            )
                        ]
                        spawned_tank = True
                        break
                    elif tutorial_step == 5:
                        spawn = pygame.Vector2(710, TUTORIAL_CENTER_SPAWN_Y)
                        direction = (CENTER - spawn).normalize()
                        tutorial_bugs = [Bug(position=spawn, velocity=direction * 45, bug_type="normal")]
                        spawned_tank = True
                        break
                    elif tutorial_step == 6:
                        spawn = pygame.Vector2(710, TUTORIAL_CENTER_SPAWN_Y)
                        direction = (CENTER - spawn).normalize()
                        tutorial_bugs = [Bug(position=spawn, velocity=direction * 45, bug_type="normal")]
                        spawned_tank = True
                        break
                    elif tutorial_step == 7:
                        tutorial_bugs = []
                        for shift in (-70, 0, 70):
                            spawn = pygame.Vector2(WIDTH // 2 + shift, TUTORIAL_CENTER_SPAWN_Y)
                            direction = (CENTER - spawn).normalize()
                            tutorial_bugs.append(Bug(position=spawn, velocity=direction * 35, bug_type="normal"))
                        spawned_tank = True
                        break
                    elif tutorial_step == 8:
                        tutorial_bugs = []
                        for shift in (-90, 0, 90):
                            spawn = pygame.Vector2(WIDTH // 2 + shift, TUTORIAL_LOW_ROW_Y)
                            direction = (CENTER - spawn).normalize()
                            tutorial_bugs.append(Bug(position=spawn, velocity=direction * 38, bug_type="normal"))
                        spawned_tank = True
                        break
                else:
                    survivors.append(bug)
            if not spawned_tank:
                tutorial_bugs = survivors

            if tutorial_step == 7 and not tutorial_bugs and not tutorial_bonuses:
                tutorial_step = 8
                tutorial_poison_uses = 1
                for shift in (-90, 0, 90):
                    spawn = pygame.Vector2(WIDTH // 2 + shift, TUTORIAL_LOW_ROW_Y)
                    direction = (CENTER - spawn).normalize()
                    tutorial_bugs.append(Bug(position=spawn, velocity=direction * 38, bug_type="normal"))

        surf = frame_buf
        if mode == "menu" and menu_bg_full is not None:
            surf.blit(menu_bg_full, (0, 0))
        elif game_field_bg is not None and (
            mode == "game" or (mode == "tutorial" and tutorial_step > 0)
        ):
            surf.blit(game_field_bg, (0, 0))
        else:
            if plain_bg is not None:
                surf.blit(plain_bg, (0, 0))
            else:
                surf.fill((132, 188, 84))

        plain_bg_shown = (
            plain_bg is not None
            and not (mode == "menu" and menu_bg_full is not None)
            and not (
                game_field_bg is not None
                and (mode == "game" or (mode == "tutorial" and tutorial_step > 0))
            )
        )
        btn_text_color = (255, 255, 255) if plain_bg_shown else (20, 35, 20)
        ui_title_fg = (255, 255, 255) if plain_bg_shown else (28, 45, 28)
        stats_text_fg = (255, 255, 255) if plain_bg_shown else (25, 40, 25)

        if mode == "menu":
            title = big_font.render(tr(ui_lang, "menu_title"), True, ui_title_fg)
            subtitle = small_font.render(tr(ui_lang, "menu_subtitle"), True, ui_title_fg)
            surf.blit(title, title.get_rect(center=(WIDTH // 2, 130)))
            surf.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 175)))
            draw_button(
                surf, start_button, tr(ui_lang, "play"), menu_play_font, mouse_pos, text_color=btn_text_color
            )
            draw_button(
                surf, tutorial_button, tr(ui_lang, "tutorial"), menu_secondary_font, mouse_pos, text_color=btn_text_color
            )
            draw_button(
                surf, stats_button, tr(ui_lang, "stats"), menu_secondary_font, mouse_pos, text_color=btn_text_color
            )
            draw_button(
                surf,
                settings_menu_button,
                tr(ui_lang, "settings"),
                menu_secondary_font,
                mouse_pos,
                text_color=btn_text_color,
            )
            draw_button(surf, exit_button, tr(ui_lang, "exit"), menu_secondary_font, mouse_pos, text_color=btn_text_color)

        elif mode == "settings":
            title = big_font.render(tr(ui_lang, "settings_title"), True, ui_title_fg)
            surf.blit(title, title.get_rect(center=(WIDTH // 2, SETTINGS_TITLE_CY)))
            lang_hdr = small_font.render(tr(ui_lang, "lang_section"), True, ui_title_fg)
            surf.blit(lang_hdr, lang_hdr.get_rect(center=(WIDTH // 2, SETTINGS_LANG_CY)))
            cur_lang_name = (
                tr(ui_lang, "lang_ru")
                if ui_lang == LANG_RU
                else tr(ui_lang, "lang_ocs")
                if ui_lang == LANG_OCS
                else tr(ui_lang, "lang_maya")
            )
            tri = "▲" if settings_lang_dropdown_open else "▼"
            trigger_label = f"{tr(ui_lang, 'lang_section')}: {cur_lang_name}  {tri}"
            draw_button(
                surf,
                settings_lang_trigger_rect,
                trigger_label,
                menu_secondary_font,
                mouse_pos,
                text_color=btn_text_color,
            )
            if settings_lang_dropdown_open:
                rows = settings_lang_popup_rows()
                pad = 6
                panel = pygame.Rect(
                    rows[0][1].x - pad,
                    rows[0][1].y - pad,
                    rows[0][1].w + 2 * pad,
                    len(rows) * rows[0][1].h + 2 * pad,
                )
                pygame.draw.rect(surf, (248, 252, 240), panel, border_radius=10)
                pygame.draw.rect(surf, (55, 72, 42), panel, width=2, border_radius=10)
                for code, opt_rect in rows:
                    if code == ui_lang:
                        sel = opt_rect.inflate(-4, -4)
                        pygame.draw.rect(surf, (210, 228, 188), sel, border_radius=6)
                    lbl = tr(ui_lang, "lang_ru") if code == LANG_RU else tr(ui_lang, "lang_ocs") if code == LANG_OCS else tr(ui_lang, "lang_maya")
                    draw_button(surf, opt_rect, lbl, small_font, mouse_pos, text_color=btn_text_color)
            trk = settings_graphics_track
            meme_draw_h = 0
            if settings_meme_raw is not None:
                m_src_w = max(1, settings_meme_raw.get_width())
                m_src_h = max(1, settings_meme_raw.get_height())
                mw = trk.w
                mh = int(m_src_h * mw / m_src_w)
                mh = min(mh, SETTINGS_MEME_MAX_H)
                meme_scaled = pygame.transform.smoothscale(settings_meme_raw, (mw, mh))
                surf.blit(meme_scaled, (trk.x, SETTINGS_MEME_TOP))
                meme_draw_h = mh
            gfx_hdr_y = SETTINGS_MEME_TOP + meme_draw_h + 1 - 8
            gfx_hdr = small_font.render(tr(ui_lang, "opt_graphics"), True, ui_title_fg)
            surf.blit(gfx_hdr, gfx_hdr.get_rect(midtop=(WIDTH // 2, gfx_hdr_y)))
            pygame.draw.rect(surf, (218, 228, 200), trk, border_radius=6)
            pygame.draw.rect(surf, (55, 72, 42), trk, width=2, border_radius=6)
            for step_i in range(GRAPHICS_QUALITY_MAX + 1):
                tx = trk.x + int(step_i / GRAPHICS_QUALITY_MAX * (trk.w - 1))
                pygame.draw.line(surf, (90, 100, 70), (tx, trk.y + 3), (tx, trk.bottom - 3), 2)
            thumb_x = trk.x + int(graphics_quality / GRAPHICS_QUALITY_MAX * (trk.w - 1))
            pygame.draw.circle(surf, (248, 252, 236), (thumb_x, trk.centery), 10)
            pygame.draw.circle(surf, (55, 72, 42), (thumb_x, trk.centery), 10, 2)
            step_txt = small_font.render(
                f"{graphics_quality + 1} / {GRAPHICS_QUALITY_MAX + 1}", True, ui_title_fg
            )
            surf.blit(step_txt, step_txt.get_rect(midtop=(WIDTH // 2, trk.bottom + 4)))
            sound_label = tr(
                ui_lang,
                "opt_sound",
                state=tr(ui_lang, "on" if settings_sound_on else "off"),
            )
            draw_button(
                surf, settings_sound_rect, sound_label, menu_secondary_font, mouse_pos, text_color=btn_text_color
            )
            hints_label = tr(
                ui_lang,
                "opt_hints",
                state=tr(ui_lang, "on" if settings_tutorial_hints else "off"),
            )
            draw_button(
                surf, settings_hints_rect, hints_label, menu_secondary_font, mouse_pos, text_color=btn_text_color
            )
            draw_button(
                surf, back_button, tr(ui_lang, "back_menu"), menu_font, mouse_pos, text_color=btn_text_color
            )

        elif mode == "tutorial":
            if tutorial_step > 0:
                tutorial_arrow_start: tuple[int, int] | None = None
                tutorial_arrow_end: tuple[int, int] | pygame.Vector2 | None = None

                draw_bush(surf, center_radius, bush_sprite)
                for bonus in tutorial_bonuses:
                    bonus.draw(surf)
                for bug in tutorial_bugs:
                    bug.draw(surf, bug_sprites)
                if tutorial_step == 1 and tutorial_bugs:
                    tutorial_arrow_start = (180, 124)
                    tutorial_arrow_end = tutorial_bugs[0].position
                elif tutorial_step == 2:
                    tutorial_arrow_start = (215, 124)
                    tutorial_arrow_end = CENTER
                elif tutorial_step == 3 and tutorial_bugs:
                    tutorial_arrow_start = (230, 124)
                    tutorial_arrow_end = tutorial_bugs[0].position
                elif tutorial_step == 4 and tutorial_bugs:
                    tutorial_arrow_start = (210, 124)
                    tutorial_arrow_end = tutorial_bugs[0].position
                elif tutorial_step == 5:
                    tutorial_arrow_start = (230, UI_SHELF_TOP - 28)
                    tutorial_arrow_end = bonus_slot_rects["freeze"].center
                elif tutorial_step == 6:
                    tutorial_arrow_start = (230, UI_SHELF_TOP - 28)
                    tutorial_arrow_end = bonus_slot_rects["life"].center
                elif tutorial_step == 7:
                    tutorial_arrow_start = (230, UI_SHELF_TOP - 28)
                    tutorial_arrow_end = bonus_slot_rects["bomb"].center
                elif tutorial_step == 8:
                    jar_sq = poison_jar_square_rect(poison_button_rect)
                    tutorial_arrow_start = (jar_sq.centerx, min(HEIGHT - 70, jar_sq.bottom + 72))
                    tutorial_arrow_end = pygame.Vector2(float(jar_sq.centerx), float(jar_sq.bottom + 4))

                pygame.draw.rect(surf, (204, 224, 188), bonus_shelf_rect, border_radius=10)
                pygame.draw.rect(surf, (70, 90, 50), bonus_shelf_rect, width=2, border_radius=10)
                for bonus_type, slot_rect in bonus_slot_rects.items():
                    pygame.draw.rect(surf, (230, 238, 214), slot_rect, border_radius=8)
                    pygame.draw.rect(surf, (70, 90, 50), slot_rect, width=1, border_radius=8)
                    draw_bonus_token(
                        surf,
                        bonus_type,
                        slot_rect.center,
                        small_font,
                        radius=13,
                        shelf_icons=bonus_shelf_icons,
                        shelf_has_stock=(tutorial_bonus_inventory.get(bonus_type, 0) > 0),
                    )
                    count_label = small_font.render(str(tutorial_bonus_inventory.get(bonus_type, 0)), True, TUTORIAL_TEXT_COLOR)
                    surf.blit(count_label, (slot_rect.right - 14, slot_rect.y + 2))
                if tutorial_drag_bonus_type is not None:
                    draw_bonus_token(
                        surf,
                        tutorial_drag_bonus_type,
                        tutorial_drag_bonus_pos,
                        small_font,
                        radius=15,
                        shelf_icons=bonus_shelf_icons,
                        shelf_has_stock=True,
                    )
                if tutorial_step >= 8:
                    draw_poison_button(
                        surf,
                        poison_button_rect,
                        tutorial_poison_uses,
                        small_font,
                        mouse_pos,
                        poison_image,
                        poison_empty_image,
                    )
                if tutorial_arrow_start is not None and tutorial_arrow_end is not None:
                    draw_tutorial_arrow(surf, tutorial_arrow_start, tutorial_arrow_end)

            tut_hud = [
                tr(ui_lang, "tut_score", score=tutorial_score),
                tr(ui_lang, "tut_lives", lives=tutorial_lives),
            ]
            if tutorial_freeze_timer > 0:
                tut_hud.append(tr(ui_lang, "tut_freeze", t=f"{tutorial_freeze_timer:.1f}"))
            for idx, line in enumerate(tut_hud):
                label = font.render(line, True, TUTORIAL_TEXT_COLOR)
                surf.blit(label, (12, 8 + idx * 30))

            if tutorial_step == 0:
                text = [tr(ui_lang, f"tut_intro_{i}") for i in range(10)]
                if not settings_tutorial_hints:
                    text = text[:2]
                for idx, line in enumerate(text):
                    label = font.render(line, True, TUTORIAL_TEXT_COLOR)
                    surf.blit(label, (56, 136 + idx * 32))
                draw_button(
                    surf,
                    tutorial_start_button,
                    tr(ui_lang, "tutorial_start"),
                    menu_font,
                    mouse_pos,
                    text_color=btn_text_color,
                )
            elif tutorial_step == 1:
                label = font.render(tr(ui_lang, "tut_s1"), True, TUTORIAL_TEXT_COLOR)
                surf.blit(label, (70, 170))
            elif tutorial_step == 2:
                label = font.render(tr(ui_lang, "tut_s2"), True, TUTORIAL_TEXT_COLOR)
                surf.blit(label, (70, 170))
            elif tutorial_step == 3:
                label = font.render(tr(ui_lang, "tut_s3"), True, TUTORIAL_TEXT_COLOR)
                surf.blit(label, (70, 170))
            elif tutorial_step == 4:
                label = font.render(tr(ui_lang, "tut_s4"), True, TUTORIAL_TEXT_COLOR)
                surf.blit(label, (70, 170))
            elif tutorial_step == 5:
                label = font.render(tr(ui_lang, "tut_s5"), True, TUTORIAL_TEXT_COLOR)
                surf.blit(label, (70, 170))
                if settings_tutorial_hints:
                    tip = small_font.render(tr(ui_lang, "tut_s5_tip"), True, TUTORIAL_TEXT_COLOR)
                    surf.blit(tip, (70, 205))
            elif tutorial_step == 6:
                label = font.render(tr(ui_lang, "tut_s6"), True, TUTORIAL_TEXT_COLOR)
                surf.blit(label, (70, 170))
                if settings_tutorial_hints:
                    tip = small_font.render(tr(ui_lang, "tut_s6_tip"), True, TUTORIAL_TEXT_COLOR)
                    surf.blit(tip, (70, 205))
            elif tutorial_step == 7:
                label = font.render(tr(ui_lang, "tut_s7"), True, TUTORIAL_TEXT_COLOR)
                surf.blit(label, (70, 170))
                if settings_tutorial_hints:
                    tip = small_font.render(tr(ui_lang, "tut_s7_tip"), True, TUTORIAL_TEXT_COLOR)
                    surf.blit(tip, (70, 205))
            elif tutorial_step == 8:
                label = font.render(tr(ui_lang, "tut_s8"), True, TUTORIAL_TEXT_COLOR)
                surf.blit(label, (70, 170))
                if settings_tutorial_hints:
                    tip = small_font.render(tr(ui_lang, "tut_s8_tip"), True, TUTORIAL_TEXT_COLOR)
                    surf.blit(tip, (70, 205))
            elif tutorial_step == 9:
                done = font.render(tr(ui_lang, "tut_done"), True, TUTORIAL_TEXT_COLOR)
                tip = small_font.render(tr(ui_lang, "tut_done_tip"), True, TUTORIAL_TEXT_COLOR)
                surf.blit(done, (70, 170))
                surf.blit(tip, (70, 210))

            draw_button(
                surf, back_button, tr(ui_lang, "back_menu"), menu_font, mouse_pos, text_color=btn_text_color
            )

        elif mode == "stats":
            title = big_font.render(tr(ui_lang, "stats_title"), True, ui_title_fg)
            surf.blit(title, title.get_rect(center=(WIDTH // 2, 90)))

            games = int(stats["games_played"])
            avg_score = int(int(stats["total_score"]) / games) if games > 0 else 0
            stats_lines = [
                tr(ui_lang, "stats_games", n=games),
                tr(ui_lang, "stats_best", n=int(stats["best_score"])),
                tr(ui_lang, "stats_total", n=int(stats["total_score"])),
                tr(ui_lang, "stats_kills", n=int(stats["total_kills"])),
                tr(ui_lang, "stats_reached", n=int(stats["total_reached_center"])),
                tr(ui_lang, "stats_avg", n=avg_score),
            ]
            for idx, line in enumerate(stats_lines):
                label = font.render(line, True, stats_text_fg)
                surf.blit(label, (120, 122 + idx * 30))

            pygame.draw.rect(surf, (205, 225, 180), stats_list_rect, border_radius=8)
            pygame.draw.rect(surf, (70, 90, 50), stats_list_rect, width=2, border_radius=8)
            stats_history_fg = (12, 12, 12)
            history_title = small_font.render(tr(ui_lang, "stats_history"), True, stats_history_fg)
            surf.blit(history_title, (stats_list_rect.x + 12, stats_list_rect.y - 28))

            history = stats.get("game_history", [])
            if not isinstance(history, list):
                history = []
            visible_rows = max(1, stats_list_rect.height // history_line_height)
            max_scroll = max(0, len(history) - visible_rows)
            stats_scroll = min(stats_scroll, max_scroll)
            if history:
                history_desc = list(reversed(history))
                start = stats_scroll
                end = min(len(history_desc), stats_scroll + visible_rows)
                visible_items = history_desc[start:end]
                for idx, item in enumerate(visible_items):
                    if not isinstance(item, dict):
                        continue
                    line = tr(
                        ui_lang,
                        "hist_line",
                        idx=len(history_desc) - (start + idx),
                        date=item.get("date", "--"),
                        pts=tr(ui_lang, "hist_pts"),
                        s=item.get("score", 0),
                        bugs=tr(ui_lang, "hist_bugs"),
                        k=item.get("kills", 0),
                        skip=tr(ui_lang, "hist_skip"),
                        r=item.get("reached", 0),
                        wave=tr(ui_lang, "hist_wave"),
                        w=item.get("wave", 0),
                        time=tr(ui_lang, "hist_time"),
                        d=item.get("duration", 0),
                    )
                    item_score = int(item.get("score", 0))
                    is_win = bool(item.get("won", False))
                    is_best_score_game = item_score == int(stats.get("best_score", 0))
                    if is_win:
                        line_color = (198, 145, 25)
                    elif is_best_score_game:
                        line_color = (175, 35, 35)
                    else:
                        line_color = stats_history_fg
                    label = small_font.render(line, True, line_color)
                    surf.blit(label, (stats_list_rect.x + 10, stats_list_rect.y + 8 + idx * history_line_height))
            else:
                empty = font.render(tr(ui_lang, "stats_empty"), True, stats_history_fg)
                surf.blit(empty, empty.get_rect(center=stats_list_rect.center))

            draw_button(
                surf, back_button, tr(ui_lang, "back_menu"), menu_font, mouse_pos, text_color=btn_text_color
            )

        elif mode == "game":
            draw_bush(surf, center_radius, bush_sprite)
            for bonus in bonuses:
                bonus.draw(surf)
            for bug in bugs:
                bug.draw(surf, bug_sprites)

            gh, go = (
                ((255, 255, 255), (18, 22, 16))
                if plain_bg_shown
                else (GAME_HUD_TEXT, GAME_HUD_OUTLINE)
            )
            blit_game_hud_line(
                surf, font, tr(ui_lang, "hud_score", score=score), (12, 8), text_color=gh, outline_color=go
            )
            blit_game_hud_line(
                surf, font, tr(ui_lang, "hud_lives", lives=lives), (12, 36), text_color=gh, outline_color=go
            )
            blit_game_hud_line(
                surf,
                font,
                tr(ui_lang, "hud_wave", wave=max(1, wave_number)),
                (12, 64),
                text_color=gh,
                outline_color=go,
            )
            if wave_number >= MAX_WAVES:
                timer_text = tr(ui_lang, "hud_wave_final")
            else:
                timer_text = tr(
                    ui_lang,
                    "hud_wave_timer",
                    n=max(0, int(WAVE_INTERVAL_SECONDS - elapsed_since_wave)),
                )
            blit_game_hud_line(
                surf, small_font, timer_text, (12, 92), text_color=gh, outline_color=go
            )
            if freeze_timer > 0:
                blit_game_hud_line(
                    surf,
                    small_font,
                    tr(ui_lang, "hud_freeze", t=f"{freeze_timer:.1f}"),
                    (12, 120),
                    text_color=gh,
                    outline_color=go,
                )

            pygame.draw.rect(surf, (204, 224, 188), bonus_shelf_rect, border_radius=10)
            pygame.draw.rect(surf, (70, 90, 50), bonus_shelf_rect, width=2, border_radius=10)
            for bonus_type, slot_rect in bonus_slot_rects.items():
                pygame.draw.rect(surf, (230, 238, 214), slot_rect, border_radius=8)
                pygame.draw.rect(surf, (70, 90, 50), slot_rect, width=1, border_radius=8)
                draw_bonus_token(
                    surf,
                    bonus_type,
                    slot_rect.center,
                    small_font,
                    radius=13,
                    shelf_icons=bonus_shelf_icons,
                    shelf_has_stock=(bonus_inventory.get(bonus_type, 0) > 0),
                )
                shelf_cnt_color = (255, 255, 255) if plain_bg_shown else (20, 25, 20)
                count_label = small_font.render(str(bonus_inventory.get(bonus_type, 0)), True, shelf_cnt_color)
                surf.blit(count_label, (slot_rect.right - 14, slot_rect.y + 2))
            draw_poison_button(
                surf,
                poison_button_rect,
                poison_uses,
                small_font,
                mouse_pos,
                poison_image,
                poison_empty_image,
            )

            if drag_bonus_type is not None:
                draw_bonus_token(
                    surf,
                    drag_bonus_type,
                    drag_bonus_pos,
                    small_font,
                    radius=15,
                    shelf_icons=bonus_shelf_icons,
                    shelf_has_stock=True,
                )

            if game_quit_confirm_open and not game_over:
                blit_dark_overlay(surf, 120)
                q_title = font.render(tr(ui_lang, "quit_confirm_title"), True, (255, 255, 255))
                surf.blit(q_title, q_title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 28)))
                draw_button(surf, game_quit_confirm_yes_rect, tr(ui_lang, "quit_confirm_yes"), font, mouse_pos)
                draw_button(surf, game_quit_confirm_no_rect, tr(ui_lang, "quit_confirm_no"), font, mouse_pos)

            if game_over:
                blit_dark_overlay(surf, 130)
                title_text = tr(ui_lang, "game_win") if run_won else tr(ui_lang, "game_over")
                subtitle_text = tr(ui_lang, "final_score", score=score)
                title = big_font.render(title_text, True, (255, 255, 255))
                subtitle = font.render(subtitle_text, True, (255, 255, 255))
                surf.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))
                surf.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 8)))
                draw_button(surf, game_over_restart_button, tr(ui_lang, "again"), font, mouse_pos)
                draw_button(surf, game_over_menu_button, tr(ui_lang, "to_menu"), font, mouse_pos)

        if graphics_quality <= 0:
            screen.blit(surf, (0, 0))
        else:
            screen.blit(scale_surface_graphics_quality(surf, (WIDTH, HEIGHT), graphics_quality), (0, 0))
        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    game_loop()
