import sys
import os
import shutil
import time
import json
import random
import asyncio
import websockets
import threading
import psutil
import socket
import io
import gc
import qrcode
import subprocess
import struct
import zlib
import re
import shlex
import webbrowser

GITHUB_URL = "https://github.com/Pyazi/Cult-Altar-Dashboard"

IS_WINDOWS = sys.platform == "win32"
IS_LINUX = sys.platform.startswith("linux")

if IS_WINDOWS:
    import ctypes
    import winreg
else:
    ctypes = None
    winreg = None
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from PyQt6.QtWidgets import (QApplication, QMainWindow, QGraphicsScene, 
                             QGraphicsView, QGraphicsRectItem, QGraphicsTextItem,
                             QGraphicsPixmapItem, QGraphicsEllipseItem,
                             QPushButton, QVBoxLayout, QHBoxLayout, QWidget, 
                             QMessageBox, QLabel, QFileDialog, QInputDialog, 
                             QTabWidget, QCheckBox, QComboBox, QSpinBox, 
                             QGroupBox, QDialog, QMenu, QSystemTrayIcon, QScrollArea,
                             QStackedWidget, QFrame, QColorDialog, QLineEdit)
from PyQt6.QtCore import Qt, QPointF, QTimer
from PyQt6.QtGui import (QFont, QPen, QColor, QBrush, QPixmap, QMovie, QIcon,
                         QAction, QPainterPath, QPainter, QKeySequence, QShortcut)

# Определяем пути для режима .exe (PyInstaller) и обычного .py
if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
    BASE_DIR = os.path.dirname(sys.executable)
    RESOURCE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    RESOURCE_DIR = BASE_DIR

os.chdir(BASE_DIR)

def get_resource_path(relative_path):
    """Получение абсолютного пути к ресурсу для dev-режима и для PyInstaller (sys._MEIPASS)."""
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        path = os.path.join(sys._MEIPASS, relative_path)
        if os.path.exists(path):
            return path
    local_path = os.path.join(BASE_DIR, relative_path)
    if os.path.exists(local_path):
        return local_path
    return os.path.join(RESOURCE_DIR, relative_path)

# Распаковываем index.html и ресурсы из .exe рядом с программой для HTTP-сервера и кастомизации
if getattr(sys, 'frozen', False):
    for fname in ["index.html", "cult_altar.ico", "languages.json", "cult_preset.json"]:
        bundled_f = os.path.join(RESOURCE_DIR, fname)
        local_f = os.path.join(BASE_DIR, fname)
        if os.path.exists(bundled_f) and not os.path.exists(local_f):
            try:
                shutil.copy2(bundled_f, local_f)
            except Exception:
                pass
    bundled_html = os.path.join(RESOURCE_DIR, "index.html")
    local_html = os.path.join(BASE_DIR, "index.html")
    if os.path.exists(bundled_html):
        try:
            shutil.copy2(bundled_html, local_html)
        except Exception:
            pass

PRESET_FILE = "cult_preset.json"
CONFIG_FILE = "cult_config.json"
LANG_FILE = "languages.json"
MEDIA_DIR = "cult_media"
AUTOSTART_REG_NAME = "CultAltarDashboard"
os.makedirs(MEDIA_DIR, exist_ok=True)

DEFAULT_LANGUAGES = {
    "ru": {
        "name": "Русский",
        "pc": {
            "app_title": "Altar Dashboard",
            "tab_altar": "Конструктор",
            "tab_omens": "Уведомления",
            "tab_settings": "Настройки",
            "btn_deploy": "Применить на экран",
            "btn_about": "О проекте",
            "btn_save_preset": "Сохранить",
            "btn_load_preset": "Загрузить",
            "btn_del_selected": "Удалить",
            "btn_clear_canvas": "Очистить",
            "lbl_add_widgets": "✦ ДОБАВИТЬ ВИДЖЕТ",
            "w_clock": "♛ Время",
            "w_cpu": "🗡 CPU",
            "w_ram": "👁 RAM",
            "w_disk": "💎 Диск",
            "w_uptime": "⏳ Аптайм",
            "w_battery": "🔋 Батарея",
            "w_temp": "🌡 Темп.",
            "w_network": "🌐 Сеть",
            "w_spotify": "🎵 Spotify",
            "w_volume": "🔊 Громкость",
            "w_launcher": "🔮 Ярлык",
            "w_image": "🖼 Картинка",
            "w_omen": "🔔 Уведомление",
            "sec_appearance": "✦ ОФОРМЛЕНИЕ",
            "sec_ui_mode": "Тема приложения",
            "ui_dark": "Тёмная",
            "ui_light": "Светлая",
            "sec_theme": "Тема смартфона",
            "sec_font": "Шрифт виджетов",
            "font_auto": "По теме (Авто)",
            "font_sans": "Чистый модерн (Sans)",
            "font_serif": "Классика с засечками (Serif)",
            "font_mono": "Цифровой терминал (Mono)",
            "font_display": "Узкий постер (Impact)",
            "font_iphone_bold": "Жирный округлый (iOS Bold)",
            "font_ultra_bold": "Сверхжирный заглавный (Black)",
            "font_smooth": "Мягкий широкий (Verdana)",
            "font_thin": "Тонкий минимал (Ultra Light)",
            "font_elegant": "Элегантный курсив (Italic)",
            "font_minecraft": "Minecraft (Пиксельный)",
            "sec_lang": "Язык",
            "sec_canvas": "✦ ЭКРАН СМАРТФОНА",
            "sec_net": "✦ СЕТЬ И ДОСТУП",
            "sec_system": "✦ СИСТЕМА",
            "sec_autostart": "Автозапуск с Windows",
            "sec_pin": "PIN-код",
            "lbl_profile": "Профиль:",
            "lbl_width": "Ширина:",
            "lbl_height": "Высота:",
            "btn_apply_res": "Применить",
            "lbl_dimmer": "Ночной режим:",
            "dimmer_100": "100% (Обычная яркость)",
            "dimmer_75": "75% (Мягкий свет)",
            "dimmer_50": "50% (Вечер)",
            "dimmer_25": "25% (Ночь)",
            "chk_oled_shift": "OLED: Сдвиг пикселей (от выгорания)",
            "chk_oled_black": "OLED: Чистый чёрный фон (#000)",
            "lbl_adapter": "Сетевой адаптер:",
            "lbl_adapter_hint": "Выберите сеть Wi-Fi/Ethernet, к которой подключён смартфон.",
            "btn_refresh": "Обновить",
            "autostart_lbl": "Запускать сервер в фоне при старте ПК:",
            "autostart_on": "В автозапуске (Убрать)",
            "autostart_off": "Добавить в автозапуск",
            "sec_autostart_linux": "Автозапуск Linux (systemd)",
            "autostart_linux_lbl": "Запускать сервер в фоне при входе (systemd):",
            "autostart_linux_on": "Служба активна (Отключить)",
            "autostart_linux_off": "Включить службу",
            "sec_steam": "Игровой режим Steam",
            "steam_lbl": "Добавить приложение в Steam для запуска из Gaming Mode:",
            "btn_add_to_steam": "🎮 Добавить в Steam",
            "steam_added_title": "Steam",
            "steam_added_text": "Приложение добавлено в Steam (shortcuts.vdf).\nПерезапустите Steam, чтобы оно появилось в библиотеке.",
            "steam_not_found_title": "Steam не найден",
            "steam_not_found_text": "Не удалось найти папку userdata Steam.\nУбедитесь, что Steam запускался на этом устройстве.",
            "omens_status_linux": "✅ Перехват уведомлений Linux (D-Bus) активен.",
            "pin_current": "Постоянный PIN-код:",
            "btn_regen_pin": "Сменить PIN",
            "btn_github": "GitHub",
            "qr_title": "Быстрое подключение",
            "qr_header": "Быстрое подключение",
            "qr_sub": "Наведите камеру смартфона для автовхода:",
            "qr_manual": "Ручной ввод (для старых устройств)",
            "btn_copy_link": "Скопировать ссылку",
            "btn_copied": "Скопировано!",
            "btn_close": "Закрыть",
            "tray_open": "Открыть редактор",
            "tray_close": "Выйти полностью",
            "tray_qr": "Показать QR-код",
            "tray_bubble_title": "Свёрнуто в трей",
            "tray_bubble_text": "Сервер продолжает работать в фоне.\nНажмите на иконку, чтобы открыть редактор.",
            "ritual_complete_title": "Готово",
            "ritual_complete_text": "Панель обновлена на экране смартфона.",
            "canvas_updated_title": "Размер обновлён",
            "canvas_updated_text": "Холст изменён на {w}×{h}.\nНажмите «Применить на экран», чтобы обновить телефон.",
            "preset_saved_title": "Сохранено",
            "preset_saved_text": "Раскладка сохранена в {file}.",
            "preset_loaded_title": "Загружено",
            "preset_loaded_text": "Раскладка восстановлена.",
            "preset_empty_title": "Пусто",
            "preset_empty_text": "Файл сохранения ещё не создан.",
            "pin_copied": "Скопировано!",
            "launcher_dialog_title": "Новый ярлык",
            "launcher_dialog_text": "Название кнопки на смартфоне:",
            "about_title": "О проекте — Altar Dashboard",
            "about_heading": "Altar Dashboard",
            "about_text": "Привет! Меня зовут <b>Семён</b>. Всё началось с желания дать вторую жизнь старому смартфону и сделать из него лёгкий сенсорный монитор ПК и Steam Deck.<br><br>Проект создан совместно с ИИ <b>Gemini</b>: я отвечаю за идею, дизайн и тесты на реальных устройствах, а ИИ помогает с кодом. Приложение полностью бесплатное, работает по локальной Wi-Fi сети без установки программ на телефон.<br><br>Нашли баг или есть идея? Напишите на почту: <b>pyazi.game@gmail.com</b>",
            "about_close": "Закрыть",
            "omens_info": "Выберите приложения для показа всплывающей иконки на экране. Текст сообщений не читается и не передаётся. Положение и размер иконки настраиваются виджетом «+ Уведомление» в Конструкторе.",
            "omens_status_ok": "✅ Перехват уведомлений Windows активен.",
            "omens_status_no_winrt": "ℹ️ В тестовом запуске без winrt перехват отключён (в готовом .exe он уже встроен).",
            "omens_group": "✦ ПРИЛОЖЕНИЯ",
            "omen_tg": "Telegram",
            "omen_dc": "Discord",
            "omen_st": "Steam",
            "btn_test_omen": "Тест",
            "omen_no_connection": "Сначала подключите смартфон к серверу!",
            "delete_anchor_warning": "Якорь уведомлений нельзя удалить с холста — его можно скрыть, сняв галочки на вкладке «🔔 Знамения».",
            "delete_selected_prompt": "Кликните по нужному виджету на холсте, чтобы выделить его, а затем нажмите «Удалить выбранный» или клавишу Delete.",
            "image_dialog_filter": "Изображения (*.png *.jpg *.jpeg *.gif *.webp)",
            "image_copy_error": "Не удалось скопировать файл: {err}",
            "server_not_running": "Сервер еще не запущен.",
            "copy_tooltip": "Кликните, чтобы скопировать адрес ссылки",
            "qr_tooltip": "Показать QR-код для быстрого подключения смартфона",
            "refresh_ip_tooltip": "Пересканировать сетевые адаптеры",
            "ip_primary": "Основной",
            "ip_virtual": "Виртуальный",
            "profile_phone_h": "Смартфон 16:9 (640 × 360)",
            "profile_phone_v": "Смартфон Вертикально (360 × 640)",
            "profile_phone_modern": "Современный смартфон 19.5:9 / iPhone (780 × 360)",
            "profile_phone_wide": "Широкий смартфон 20:9 (800 × 360)",
            "profile_tablet_h": "Планшет 17:10 (1024 × 600)",
            "profile_tablet_v": "Планшет Вертикально (600 × 1024)",
            "lbl_orientation": "Ориентация:",
            "orient_h": "Горизонтально",
            "orient_v": "Вертикально",
            "clients_connected": "Подключено",
            "clients_waiting": "Ожидание телефона",
            "lbl_page": "Страница:",
            "btn_guide": "Инструкция",
            "onb_window_title": "Добро пожаловать — Altar Dashboard",
            "onb_skip": "Пропустить",
            "onb_prev": "← Назад",
            "onb_next": "Далее →",
            "onb_done": "🔥 Начать работу",
            "onb_step_fmt": "Шаг {cur} из {total}",
            "onb_s1_title": "Быстрое подключение смартфона",
            "onb_s1_desc": "Подключите смартфон к тому же Wi-Fi, что и ПК, затем нажмите <b>📱 QR</b> в левой панели.<br>Наведите камеру телефона на QR-код для мгновенного входа — или введите адрес и <b>PIN</b> вручную в браузере старого Android/iOS.",
            "onb_s2_title": "Конструктор, страницы и горячие клавиши",
            "onb_s2_desc": "Добавляйте виджеты сверху, перетаскивайте их с примагничиванием и растягивайте за жёлтый уголок.<br>Используйте до <b>3 страниц</b> (на телефоне листаются свайпом), отмену <b>Ctrl+Z</b>, дублирование <b>Ctrl+D</b> и жмите <b>🔥 Применить на экран</b> — раскладка сохранится и сразу появится на телефоне.",
            "onb_s3_title": "Настройка каждого виджета (ПКМ)",
            "onb_s3_desc": "Нажмите <b>правой кнопкой мыши</b> по любому виджету на холсте, чтобы открыть его настройки.<br>Можно задать свой заголовок, цвет акцента и фон карточки, а для <b>Часов</b> — включить или скрыть секунды и дату.",
            "onb_s4_title": "Уведомления без чтения текста",
            "onb_s4_desc": "Во вкладке <b>Уведомления</b> выберите Telegram, Discord и Steam — при новом сообщении на экране телефона всплывёт аккуратная иконка (текст сообщений не читается и не передаётся).<br>Место и размер значка задаются виджетом <b>🔔 Уведомление</b> в Конструкторе.",
            "onb_s5_title": "Темы, шрифты, Ночной режим и OLED",
            "onb_s5_desc": "В <b>Настройках</b> выбирайте тёмную или светлую тему программы, 6 тем и 10 шрифтов смартфона, разрешение под любой экран, <b>Ночной режим</b> (диммер) и <b>OLED-защиту</b> (сдвиг пикселей и чистый чёрный #000).<br>Также доступны автозапуск в фоне и добавление в <b>Steam Deck</b>."
        },
        "web": {
            "setup_title": "♛ АЛТАРЬ СИСТЕМЫ ♛",
            "enter_pin": "Введите 4-значный PIN-код из окна программы:",
            "server_prefix": "Сервер: ",
            "btn_connect": "Призвать панель",
            "btn_fs": "На весь экран",
            "connecting": "Соединение с Алтарем...",
            "empty_pin": "Введите 4-значный PIN-код!",
            "bad_pin": "Неверный PIN-код! Доступ отвергнут.",
            "sleep_title": "Алтарь дремлет",
            "sleep_sub": "Ожидание пробуждения главного ПК..."
        },
        "theme_names": {
            "cult": "Cult Edition (Мрачный культ)",
            "stardew": "Stardew Valley (Уютная ферма)",
            "twilight": "Сумерки / Twilight (Modern Dark)",
            "crimson": "Crimson Dark (Графит и пламя)",
            "minecraft": "Minecraft (Пиксельные блоки)",
            "eclipse": "Eclipse (Тёмный янтарь и неон)"
        },
        "theme_titles": {
            "cult": {
                "clock": "♛ ВРЕМЯ РИТУАЛА",
                "cpu": "🗡 РВЕНИЕ CPU",
                "ram": "👁 ВЕРА RAM",
                "disk": "💎 КАЗНА DISK",
                "uptime": "⏳ ЭПОХА ПК",
                "battery": "🔋 СИЛА БАТАРЕИ",
                "temp": "🌡️ ЖАР СИСТЕМЫ",
                "network": "🌐 ПОТОК СЕТИ",
                "spotify": "🎵 ПЕСНЬ SPOTIFY",
                "volume": "🔊 ГЛАС СИСТЕМЫ",
                "launcher": "🔮 ПРИЗВАТЬ"
            },
            "stardew": {
                "clock": "🌾 ВРЕМЯ В ДОЛИНЕ",
                "cpu": "⛏ ЭНЕРГИЯ CPU",
                "ram": "🥕 УРОЖАЙ RAM",
                "disk": "📦 СУНДУК DISK",
                "uptime": "🐓 ДЕНЬ НА ФЕРМЕ",
                "battery": "⚡ ЗАПАС СИЛ",
                "temp": "🔥 ТЕПЛО ПЕЧИ",
                "network": "🌬 ВЕТЕР СЕТИ",
                "spotify": "🎶 МУЗЫКА ДЖУНИМО",
                "volume": "🍃 ЗВУКИ ПРИРОДЫ",
                "launcher": "📮 ПОСЫЛКА"
            },
            "twilight": {
                "clock": "◷ ВРЕМЯ",
                "cpu": "◈ CPU",
                "ram": "▤ RAM",
                "disk": "◉ ДИСК",
                "uptime": "◴ АПТАЙМ",
                "battery": "▰ БАТАРЕЯ",
                "temp": "◈ ТЕМПЕРАТУРА",
                "network": "⇅ СЕТЬ",
                "spotify": "♪ SPOTIFY",
                "volume": "≡ ЗВУК",
                "launcher": "▸ ЗАПУСК"
            },
            "crimson": {
                "clock": "● ВРЕМЯ",
                "cpu": "● CPU",
                "ram": "● RAM",
                "disk": "● ДИСК",
                "uptime": "● АПТАЙМ",
                "battery": "● ЗАРЯД",
                "temp": "● ТЕМПЕРАТУРА",
                "network": "● СЕТЬ",
                "spotify": "● SPOTIFY",
                "volume": "● ЗВУК",
                "launcher": "▸ ЗАПУСК"
            },
            "minecraft": {
                "clock": "🕒 ВРЕМЯ МИРА",
                "cpu": "⛏ РЕДСТОУН CPU",
                "ram": "🧱 ПАМЯТЬ RAM",
                "disk": "💎 СУНДУК DISK",
                "uptime": "☀ ДЕНЬ МИРА",
                "battery": "⚡ ЗАРЯД XP",
                "temp": "🔥 ЛАВА / ТЕМП",
                "network": "🌐 СЕТЬ",
                "spotify": "🎵 ПРОИГРЫВАТЕЛЬ",
                "volume": "🔊 НОТНЫЙ БЛОК",
                "launcher": "🟩 ЗАПУСК"
            },
            "eclipse": {
                "clock": "◷ ВРЕМЯ",
                "cpu": "◈ CPU",
                "ram": "▤ RAM",
                "disk": "◉ ДИСК",
                "uptime": "◴ АПТАЙМ",
                "battery": "▰ БАТАРЕЯ",
                "temp": "◈ ТЕМПЕРАТУРА",
                "network": "⇅ СЕТЬ",
                "spotify": "♪ SPOTIFY",
                "volume": "≡ ЗВУК",
                "launcher": "▸ ЗАПУСК"
            }
        }
    },
    "en": {
        "name": "English",
        "pc": {
            "app_title": "Altar Dashboard",
            "tab_altar": "Dashboard",
            "tab_omens": "Notifications",
            "tab_settings": "Settings",
            "btn_deploy": "Apply to Screen",
            "btn_about": "About",
            "btn_save_preset": "Save",
            "btn_load_preset": "Load",
            "btn_del_selected": "Delete",
            "btn_clear_canvas": "Clear",
            "lbl_add_widgets": "✦ ADD WIDGET",
            "w_clock": "♛ Clock",
            "w_cpu": "🗡 CPU",
            "w_ram": "👁 RAM",
            "w_disk": "💎 Disk",
            "w_uptime": "⏳ Uptime",
            "w_battery": "🔋 Battery",
            "w_temp": "🌡 Temp",
            "w_network": "🌐 Network",
            "w_spotify": "🎵 Spotify",
            "w_volume": "🔊 Volume",
            "w_launcher": "🔮 Shortcut",
            "w_image": "🖼 Image",
            "w_omen": "🔔 Notification",
            "sec_appearance": "✦ APPEARANCE",
            "sec_ui_mode": "App Theme",
            "ui_dark": "Dark",
            "ui_light": "Light",
            "sec_theme": "Phone Theme",
            "sec_font": "Widget Font",
            "font_auto": "Theme Default (Auto)",
            "font_sans": "Clean Modern (Sans)",
            "font_serif": "Classic Serif (Georgia)",
            "font_mono": "Digital Terminal (Mono)",
            "font_display": "Condensed Poster (Impact)",
            "font_iphone_bold": "Rounded Heavy (iOS Bold)",
            "font_ultra_bold": "Ultra Black Caps (Heavy)",
            "font_smooth": "Wide Soft (Verdana)",
            "font_thin": "Ultra Light (Thin)",
            "font_elegant": "Elegant Italic (Serif)",
            "font_minecraft": "Minecraft (Pixel)",
            "sec_lang": "Language",
            "sec_canvas": "✦ PHONE SCREEN",
            "sec_net": "✦ NETWORK & ACCESS",
            "sec_system": "✦ SYSTEM",
            "sec_autostart": "Autostart with Windows",
            "sec_pin": "PIN Code",
            "lbl_profile": "Profile:",
            "lbl_width": "Width:",
            "lbl_height": "Height:",
            "btn_apply_res": "Apply",
            "lbl_dimmer": "Night dimmer:",
            "dimmer_100": "100% (Full brightness)",
            "dimmer_75": "75% (Soft)",
            "dimmer_50": "50% (Evening)",
            "dimmer_25": "25% (Night)",
            "chk_oled_shift": "OLED: Pixel shift (burn-in protection)",
            "chk_oled_black": "OLED: True black background (#000)",
            "lbl_adapter": "Network adapter:",
            "lbl_adapter_hint": "Choose the Wi-Fi/Ethernet network your phone is connected to.",
            "btn_refresh": "Refresh",
            "autostart_lbl": "Run server silently on PC startup:",
            "autostart_on": "Enabled (Remove)",
            "autostart_off": "Enable Autostart",
            "sec_autostart_linux": "Linux Autostart (systemd)",
            "autostart_linux_lbl": "Run server in background at login (systemd):",
            "autostart_linux_on": "Service active (Disable)",
            "autostart_linux_off": "Enable service",
            "sec_steam": "Steam Gaming Mode",
            "steam_lbl": "Add app to Steam to launch from Gaming Mode:",
            "btn_add_to_steam": "🎮 Add to Steam",
            "steam_added_title": "Steam",
            "steam_added_text": "Added to Steam (shortcuts.vdf).\nRestart Steam to see it in your library.",
            "steam_not_found_title": "Steam Not Found",
            "steam_not_found_text": "Could not find Steam userdata folder.\nMake sure Steam has been launched at least once.",
            "omens_status_linux": "✅ Linux notification listener (D-Bus) is active.",
            "pin_current": "Permanent PIN:",
            "btn_regen_pin": "Change PIN",
            "btn_github": "GitHub",
            "qr_title": "Quick Connection",
            "qr_header": "Quick Connection",
            "qr_sub": "Scan with your phone camera to connect:",
            "qr_manual": "Manual entry (older devices)",
            "btn_copy_link": "Copy Link",
            "btn_copied": "Copied!",
            "btn_close": "Close",
            "tray_open": "Open Editor",
            "tray_close": "Exit Completely",
            "tray_qr": "Show QR Code",
            "tray_bubble_title": "Minimized to Tray",
            "tray_bubble_text": "Server keeps running in the background.\nClick the icon to reopen the editor.",
            "ritual_complete_title": "Done",
            "ritual_complete_text": "Dashboard updated on your phone.",
            "canvas_updated_title": "Size Updated",
            "canvas_updated_text": "Canvas resized to {w}×{h}.\nClick 'Apply to Screen' to update your phone.",
            "preset_saved_title": "Saved",
            "preset_saved_text": "Layout saved to {file}.",
            "preset_loaded_title": "Loaded",
            "preset_loaded_text": "Layout restored.",
            "preset_empty_title": "Empty",
            "preset_empty_text": "Save file has not been created yet.",
            "pin_copied": "Copied!",
            "launcher_dialog_title": "New Shortcut",
            "launcher_dialog_text": "Button label on smartphone:",
            "about_title": "About — Altar Dashboard",
            "about_heading": "Altar Dashboard",
            "about_text": "Hi! My name is <b>Semyon</b>. This project started with an idea to give an old smartphone a second life as a lightweight touch monitor and remote for PC and Steam Deck.<br><br>Built together with <b>Gemini</b> AI: I handle the vision, design, and testing on real devices while AI helps with the code. Completely free, runs over local Wi-Fi with zero apps needed on your phone.<br><br>Found a bug or have an idea? Email me: <b>pyazi.game@gmail.com</b>",
            "about_close": "Close",
            "omens_info": "Choose apps that trigger a floating badge on your phone. Message text is never read or transmitted. Place the badge using '+ Notification' in the Dashboard.",
            "omens_status_ok": "✅ Windows notification listener is active.",
            "omens_status_no_winrt": "ℹ️ Disabled in raw Python test mode without winrt (bundled automatically in the .exe release).",
            "omens_group": "✦ APPLICATIONS",
            "omen_tg": "Telegram",
            "omen_dc": "Discord",
            "omen_st": "Steam",
            "btn_test_omen": "Test",
            "omen_no_connection": "Connect your smartphone to the server first!",
            "delete_anchor_warning": "The notification anchor cannot be removed from canvas — hide it by unchecking omens in the '🔔 Omens' tab.",
            "delete_selected_prompt": "Click a widget on the canvas to select it, then click 'Delete Selected' or press Delete.",
            "image_dialog_filter": "Images (*.png *.jpg *.jpeg *.gif *.webp)",
            "image_copy_error": "Failed to copy file: {err}",
            "server_not_running": "Server is not running yet.",
            "copy_tooltip": "Click to copy link address",
            "qr_tooltip": "Show QR code for quick smartphone connection",
            "refresh_ip_tooltip": "Rescan network adapters",
            "ip_primary": "Primary",
            "ip_virtual": "Virtual",
            "profile_phone_h": "Smartphone 16:9 (640 × 360)",
            "profile_phone_v": "Smartphone Vertical (360 × 640)",
            "profile_phone_modern": "Modern Smartphone 19.5:9 / iPhone (780 × 360)",
            "profile_phone_wide": "Wide Smartphone 20:9 (800 × 360)",
            "profile_tablet_h": "Tablet 17:10 (1024 × 600)",
            "profile_tablet_v": "Tablet Vertical (600 × 1024)",
            "lbl_orientation": "Orientation:",
            "orient_h": "Horizontal",
            "orient_v": "Vertical",
            "clients_connected": "Connected",
            "clients_waiting": "Waiting for phone",
            "lbl_page": "Page:",
            "btn_guide": "Guide",
            "onb_window_title": "Welcome — Altar Dashboard",
            "onb_skip": "Skip",
            "onb_prev": "← Back",
            "onb_next": "Next →",
            "onb_done": "🔥 Get Started",
            "onb_step_fmt": "Step {cur} of {total}",
            "onb_s1_title": "Quick Smartphone Connection",
            "onb_s1_desc": "Connect your phone to the same Wi-Fi network as your PC, then click <b>📱 QR</b> in the sidebar.<br>Scan the QR code for instant login, or type the address and <b>PIN</b> manually in any older Android/iOS browser.",
            "onb_s2_title": "Dashboard Builder, Pages & Shortcuts",
            "onb_s2_desc": "Add widgets from the top bar, drag them with magnetic snapping, and resize from the bottom-right corner.<br>Use up to <b>3 pages</b> (swipe on your phone), <b>Ctrl+Z</b> to undo, <b>Ctrl+D</b> to duplicate, and click <b>🔥 Apply to Screen</b> to save and push live.",
            "onb_s3_title": "Customize Any Widget (Right-Click)",
            "onb_s3_desc": "<b>Right-click</b> any widget on the canvas to open its context menu and customization dialog.<br>Set a custom title, accent color, or card background — and for <b>Clock</b>, toggle seconds and date display.",
            "onb_s4_title": "Private App Notifications",
            "onb_s4_desc": "In the <b>Notifications</b> tab, enable Telegram, Discord, or Steam to show a floating badge on your phone (message text is never read or transmitted).<br>Adjust the badge position and size using the <b>🔔 Notification</b> widget.",
            "onb_s5_title": "Themes, Fonts, Night Dimmer & OLED",
            "onb_s5_desc": "In <b>Settings</b>, switch between Dark and Light app themes, 6 phone themes, 10 widget fonts, custom screen resolutions, <b>Night Dimmer</b>, and <b>OLED Protection</b> (pixel shift & true black #000).<br>Autostart and <b>Steam Deck</b> integration are also right there."
        },
        "web": {
            "setup_title": "♛ SYSTEM ALTAR ♛",
            "enter_pin": "Enter 4-digit PIN from the PC app:",
            "server_prefix": "Server: ",
            "btn_connect": "Summon Dashboard",
            "btn_fs": "Fullscreen",
            "connecting": "Connecting to Altar...",
            "empty_pin": "Please enter 4-digit PIN!",
            "bad_pin": "Invalid PIN! Access denied.",
            "sleep_title": "Altar is Asleep",
            "sleep_sub": "Waiting for main PC to awaken..."
        },
        "theme_names": {
            "cult": "Cult Edition (Grim Cult)",
            "stardew": "Stardew Valley (Cozy Farm)",
            "twilight": "Twilight (Modern Dark)",
            "crimson": "Crimson Dark (Matte Graphite)",
            "minecraft": "Minecraft (Blocky Pixel)",
            "eclipse": "Eclipse (Dark Amber & Glow)"
        },
        "theme_titles": {
            "cult": {
                "clock": "♛ RITUAL TIME",
                "cpu": "🗡 CPU ZEAL",
                "ram": "👁 RAM FAITH",
                "disk": "💎 DISK TREASURY",
                "uptime": "⏳ PC EPOCH",
                "battery": "🔋 BATTERY POWER",
                "temp": "🌡️ CORE HEAT",
                "network": "🌐 NET FLOW",
                "spotify": "🎵 SPOTIFY CHANT",
                "volume": "🔊 SYSTEM VOICE",
                "launcher": "🔮 SUMMON"
            },
            "stardew": {
                "clock": "🌾 VALLEY TIME",
                "cpu": "⛏ CPU ENERGY",
                "ram": "🥕 RAM HARVEST",
                "disk": "📦 DISK CHEST",
                "uptime": "🐓 FARM DAY",
                "battery": "⚡ ENERGY BAR",
                "temp": "🔥 HEARTH TEMP",
                "network": "🌬 NET BREEZE",
                "spotify": "🎶 JUNIMO MUSIC",
                "volume": "🍃 NATURE SOUNDS",
                "launcher": "📮 SHIPPING BIN"
            },
            "twilight": {
                "clock": "◷ CLOCK",
                "cpu": "◈ CPU",
                "ram": "▤ RAM",
                "disk": "◉ DISK",
                "uptime": "◴ UPTIME",
                "battery": "▰ BATTERY",
                "temp": "◈ TEMP",
                "network": "⇅ NETWORK",
                "spotify": "♪ SPOTIFY",
                "volume": "≡ VOLUME",
                "launcher": "▸ LAUNCH"
            },
            "crimson": {
                "clock": "● CLOCK",
                "cpu": "● CPU",
                "ram": "● RAM",
                "disk": "● DISK",
                "uptime": "● UPTIME",
                "battery": "● BATTERY",
                "temp": "● TEMP",
                "network": "● NETWORK",
                "spotify": "● SPOTIFY",
                "volume": "● VOLUME",
                "launcher": "▸ LAUNCH"
            },
            "minecraft": {
                "clock": "🕒 WORLD TIME",
                "cpu": "⛏ REDSTONE CPU",
                "ram": "🧱 MEMORY RAM",
                "disk": "💎 CHEST DISK",
                "uptime": "☀ WORLD DAY",
                "battery": "⚡ XP BATTERY",
                "temp": "🔥 LAVA TEMP",
                "network": "🌐 NETWORK",
                "spotify": "🎵 JUKEBOX",
                "volume": "🔊 NOTE BLOCK",
                "launcher": "🟩 LAUNCH"
            },
            "eclipse": {
                "clock": "◷ CLOCK",
                "cpu": "◈ CPU",
                "ram": "▤ RAM",
                "disk": "◉ DISK",
                "uptime": "◴ UPTIME",
                "battery": "▰ BATTERY",
                "temp": "◈ TEMP",
                "network": "⇅ NETWORK",
                "spotify": "♪ SPOTIFY",
                "volume": "≡ VOLUME",
                "launcher": "▸ LAUNCH"
            }
        }
    }
}

def load_languages():
    result = json.loads(json.dumps(DEFAULT_LANGUAGES))
    need_write = not os.path.exists(LANG_FILE)

    if os.path.exists(LANG_FILE):
        try:
            with open(LANG_FILE, "r", encoding="utf-8") as f:
                disk_data = json.load(f)
            if isinstance(disk_data, dict):
                # Сохраняем пользовательские дополнительные языки (кроме встроенных ru/en, которые обновляются с версией)
                for code, lang_obj in disk_data.items():
                    if code not in result and isinstance(lang_obj, dict):
                        result[code] = lang_obj
                # Если на диске встроенные ru/en устарели — пересохраняем актуальный languages.json
                for built_in in DEFAULT_LANGUAGES:
                    if disk_data.get(built_in) != DEFAULT_LANGUAGES[built_in]:
                        need_write = True
                        break
        except Exception as e:
            print(f"Ошибка загрузки languages.json: {e}")
            need_write = True

    if need_write:
        try:
            with open(LANG_FILE, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    return result.copy()

ALL_LANGUAGES = load_languages()

def tr(key, lang=None, **kwargs):
    l = lang or APP_CONFIG.get("language", "ru")
    lang_dict = ALL_LANGUAGES.get(l, ALL_LANGUAGES.get("ru", {}))
    pc_dict = lang_dict.get("pc", {})
    text = pc_dict.get(key)
    if text is None:
        text = ALL_LANGUAGES.get("ru", {}).get("pc", {}).get(key, key)
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            pass
    return text

THEMES = {
    "cult": {
        "id": "cult",
        "name_key": "cult",
        "card_bg": "#1c171c",
        "card_text": "#f2ebd9",
        "canvas_bg": "#141014",
        "scene_bg": "#161216",
        "border": "#8a1c1c",
        "accents": {
            "clock": "#f2ebd9",
            "cpu": "#d92b2b",
            "ram": "#e6b800",
            "disk": "#b366ff",
            "uptime": "#66d9ff",
            "battery": "#2ecc71",
            "temp": "#ff7043",
            "network": "#38bdf8",
            "spotify": "#1db954",
            "volume": "#e6b800",
            "launcher": "#e6b800"
        },
        "style": """
            QMainWindow, QWidget { background-color: #120f12; color: #f2ebd9; font-family: Georgia; }
            QTabWidget::pane { border: 1px solid #8a1c1c; background-color: #120f12; }
            QTabBar::tab {
                background-color: #1c171c; color: #b8ad9e; padding: 8px 16px;
                border: 1px solid #4a151b; border-bottom: none; font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #2b1419; color: #e6b800; border-color: #8a1c1c;
            }
            QPushButton { 
                background-color: #241d24; color: #f2ebd9; border: 1px solid #8a1c1c; 
                padding: 6px 9px; font-weight: bold; border-radius: 3px; font-size: 12px;
            }
            QPushButton:hover { background-color: #38252b; border-color: #d92b2b; }
            QCheckBox { font-size: 14px; spacing: 8px; padding: 4px; }
            QCheckBox::indicator { width: 18px; height: 18px; border: 1px solid #8a1c1c; background-color: #1c171c; }
            QCheckBox::indicator:checked { background-color: #8a1c1c; border-color: #e6b800; }
            QComboBox, QSpinBox {
                background-color: #1c171c; color: #f2ebd9; border: 1px solid #8a1c1c;
                padding: 5px; font-size: 13px;
            }
            QGroupBox {
                border: 1px solid #4a151b; margin-top: 12px; padding-top: 14px;
                font-weight: bold; color: #e6b800;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
        """
    },
    "stardew": {
        "id": "stardew",
        "name_key": "stardew",
        "card_bg": "#f3e5c2",
        "card_text": "#3e2410",
        "canvas_bg": "#2b1c12",
        "scene_bg": "#24180f",
        "border": "#8c5826",
        "accents": {
            "clock": "#7c4a1e",
            "cpu": "#c0392b",
            "ram": "#b8860b",
            "disk": "#8e44ad",
            "uptime": "#2980b9",
            "battery": "#27ae60",
            "temp": "#d35400",
            "network": "#2980b9",
            "spotify": "#27ae60",
            "volume": "#b8860b",
            "launcher": "#b87333"
        },
        "style": """
            QMainWindow, QWidget { background-color: #201712; color: #f7ebd2; font-family: Georgia; }
            QTabWidget::pane { border: 1px solid #8c5826; background-color: #201712; }
            QTabBar::tab {
                background-color: #2c1f18; color: #dfc8a8; padding: 8px 16px;
                border: 1px solid #5a381b; border-bottom: none; font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #442a17; color: #ffd966; border-color: #b87333;
            }
            QPushButton { 
                background-color: #33231a; color: #f7ebd2; border: 1px solid #8c5826; 
                padding: 6px 9px; font-weight: bold; border-radius: 3px; font-size: 12px;
            }
            QPushButton:hover { background-color: #4a3426; border-color: #e69138; }
            QCheckBox { font-size: 14px; spacing: 8px; padding: 4px; color: #f7ebd2; }
            QCheckBox::indicator { width: 18px; height: 18px; border: 1px solid #8c5826; background-color: #2c1f18; }
            QCheckBox::indicator:checked { background-color: #8c5826; border-color: #ffd966; }
            QComboBox, QSpinBox {
                background-color: #2c1f18; color: #f7ebd2; border: 1px solid #8c5826;
                padding: 5px; font-size: 13px;
            }
            QGroupBox {
                border: 1px solid #6e4420; margin-top: 12px; padding-top: 14px;
                font-weight: bold; color: #ffd966;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
        """
    },
    "twilight": {
        "id": "twilight",
        "name_key": "twilight",
        "card_bg": "#23202e",
        "card_text": "#e6e4f0",
        "canvas_bg": "#15131c",
        "scene_bg": "#131118",
        "border": "#3b354d",
        "accents": {
            "clock": "#a5a1b8",
            "cpu": "#f45b84",
            "ram": "#9b72f3",
            "disk": "#5299f0",
            "uptime": "#2dd4bf",
            "battery": "#2dd4bf",
            "temp": "#f45b84",
            "network": "#5299f0",
            "spotify": "#9b72f3",
            "volume": "#5299f0",
            "launcher": "#f45b84"
        },
        "style": """
            QMainWindow, QWidget { background-color: #191722; color: #e6e4f0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
            QTabWidget::pane { border: 1px solid #3b354d; background-color: #191722; }
            QTabBar::tab {
                background-color: #23202e; color: #a5a1b8; padding: 8px 16px;
                border: 1px solid #322d42; border-bottom: none; font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #2e2a3d; color: #9b72f3; border-color: #9b72f3;
            }
            QPushButton { 
                background-color: #272333; color: #e6e4f0; border: 1px solid #3b354d; 
                padding: 6px 9px; font-weight: bold; border-radius: 4px; font-size: 12px;
            }
            QPushButton:hover { background-color: #363047; border-color: #9b72f3; }
            QCheckBox { font-size: 14px; spacing: 8px; padding: 4px; color: #e6e4f0; }
            QCheckBox::indicator { width: 18px; height: 18px; border: 1px solid #3b354d; background-color: #23202e; border-radius: 3px; }
            QCheckBox::indicator:checked { background-color: #9b72f3; border-color: #9b72f3; }
            QComboBox, QSpinBox {
                background-color: #23202e; color: #e6e4f0; border: 1px solid #3b354d;
                padding: 5px; font-size: 13px; border-radius: 3px;
            }
            QGroupBox {
                border: 1px solid #3b354d; margin-top: 12px; padding-top: 14px;
                font-weight: bold; color: #9b72f3;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
        """
    },
    "crimson": {
        "id": "crimson",
        "name_key": "crimson",
        "card_bg": "#252528",
        "card_text": "#f5f5f5",
        "canvas_bg": "#18181a",
        "scene_bg": "#141416",
        "border": "#38383d",
        "accents": {
            "clock": "#9a9aa0",
            "cpu": "#ef442c",
            "ram": "#f06449",
            "disk": "#d93822",
            "uptime": "#9a9aa0",
            "battery": "#ef442c",
            "temp": "#ef442c",
            "network": "#ef442c",
            "spotify": "#ef442c",
            "volume": "#ef442c",
            "launcher": "#ef442c"
        },
        "style": """
            QMainWindow, QWidget { background-color: #1d1d1f; color: #f5f5f5; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
            QTabWidget::pane { border: 1px solid #3a3a3f; background-color: #1d1d1f; }
            QTabBar::tab {
                background-color: #28282b; color: #8e8e93; padding: 8px 16px;
                border: 1px solid #333338; border-bottom: none; font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #321f1d; color: #ef442c; border-color: #ef442c;
            }
            QPushButton { 
                background-color: #28282b; color: #f5f5f5; border: 1px solid #3a3a3f; 
                padding: 6px 9px; font-weight: bold; border-radius: 6px; font-size: 12px;
            }
            QPushButton:hover { background-color: #352524; border-color: #ef442c; }
            QCheckBox { font-size: 14px; spacing: 8px; padding: 4px; color: #f5f5f5; }
            QCheckBox::indicator { width: 18px; height: 18px; border: 1px solid #3a3a3f; background-color: #28282b; border-radius: 4px; }
            QCheckBox::indicator:checked { background-color: #ef442c; border-color: #ef442c; }
            QComboBox, QSpinBox {
                background-color: #28282b; color: #f5f5f5; border: 1px solid #3a3a3f;
                padding: 5px; font-size: 13px; border-radius: 4px;
            }
            QGroupBox {
                border: 1px solid #3a3a3f; margin-top: 12px; padding-top: 14px;
                font-weight: bold; color: #ef442c;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
        """
    },
    "minecraft": {
        "id": "minecraft",
        "name_key": "minecraft",
        "card_bg": "#313131",
        "card_text": "#ffffff",
        "canvas_bg": "#1b1b1b",
        "scene_bg": "#171717",
        "border": "#555555",
        "accents": {
            "clock": "#ffffff",
            "cpu": "#ff5555",
            "ram": "#ffaa00",
            "disk": "#55ffff",
            "uptime": "#55ff55",
            "battery": "#80ff20",
            "temp": "#ff7700",
            "network": "#55ffff",
            "spotify": "#55ff55",
            "volume": "#5599ff",
            "launcher": "#6cc349"
        },
        "style": """
            QMainWindow, QWidget { background-color: #1f1f1f; color: #ffffff; font-family: "Consolas", "DejaVu Sans Mono", monospace; }
            QTabWidget::pane { border: 2px solid #555555; background-color: #1f1f1f; }
            QTabBar::tab {
                background-color: #313131; color: #cccccc; padding: 8px 16px;
                border: 2px solid #555555; border-bottom: none; font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #3c8527; color: #ffffff; border-color: #6cc349;
            }
            QPushButton { 
                background-color: #4a4a4a; color: #ffffff; border: 2px solid #757575; 
                padding: 6px 9px; font-weight: bold; border-radius: 0px; font-size: 12px;
            }
            QPushButton:hover { background-color: #3c8527; border-color: #6cc349; }
            QCheckBox { font-size: 13px; spacing: 8px; padding: 4px; color: #ffffff; }
            QCheckBox::indicator { width: 18px; height: 18px; border: 2px solid #757575; background-color: #2b2b2b; border-radius: 0px; }
            QCheckBox::indicator:checked { background-color: #3c8527; border-color: #6cc349; }
            QComboBox, QSpinBox {
                background-color: #2b2b2b; color: #ffffff; border: 2px solid #757575;
                padding: 5px; font-size: 13px; border-radius: 0px;
            }
            QGroupBox {
                border: 2px solid #555555; margin-top: 12px; padding-top: 14px;
                font-weight: bold; color: #80ff20;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
        """
    },
    "eclipse": {
        "id": "eclipse",
        "name_key": "eclipse",
        "card_bg": "#151720",
        "card_text": "#f3f4f6",
        "canvas_bg": "#0d0e13",
        "scene_bg": "#0b0c11",
        "border": "#262938",
        "accents": {
            "clock": "#9ca3af",
            "cpu": "#ea7b35",
            "ram": "#8b5cf6",
            "disk": "#60a5fa",
            "uptime": "#34d399",
            "battery": "#34d399",
            "temp": "#f59e0b",
            "network": "#38bdf8",
            "spotify": "#8b5cf6",
            "volume": "#60a5fa",
            "launcher": "#ea7b35"
        },
        "style": ""
    }
}

ECLIPSE_DARK_STYLE = """
    QMainWindow, QWidget#rootBg, QWidget#contentBg, QStackedWidget#contentBg, QScrollArea#settingsScroll {
        background-color: #0e1017;
        color: #edf0f7;
        border: none;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans", sans-serif;
    }
    QWidget {
        color: #edf0f7;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans", sans-serif;
    }
    QLabel {
        background-color: transparent;
        color: #edf0f7;
    }
    QFrame#sidebar {
        background-color: #12121a;
        border-right: 1px solid #251e2c;
    }
    QFrame#connCard {
        background-color: #171622;
        border: 1px solid #2b2333;
        border-top: 2px solid #b91c1c;
        border-radius: 10px;
    }
    QFrame#widgetPalette, QFrame[card="true"] {
        background-color: #151520;
        border: 1px solid #262233;
        border-radius: 10px;
    }
    QFrame#canvasFrame {
        background-color: transparent;
        border: none;
    }
    QFrame[divider="true"] {
        background-color: #262133;
        max-height: 1px;
        min-height: 1px;
        border: none;
    }
    QLabel#brandTitle {
        color: #f8f1e5;
        font-size: 15px;
        font-weight: 700;
        letter-spacing: 0.4px;
    }
    QLabel#brandDot {
        color: #eab308;
        font-size: 19px;
        font-weight: bold;
    }
    QLabel#brandSub {
        color: #b88b4a;
        font-size: 9px;
        font-weight: 700;
        letter-spacing: 2px;
    }
    QLabel#cultOrnament {
        color: #6b4c3b;
        font-size: 10px;
        letter-spacing: 3px;
    }
    QLabel#sectionTitle {
        color: #f8f1e5;
        font-size: 18px;
        font-weight: 700;
    }
    QLabel#resBadge {
        background-color: #181724;
        color: #a89f96;
        border: 1px solid #2b2434;
        border-radius: 6px;
        font-size: 12px;
        padding: 4px 10px;
    }
    QLabel#pinBadge {
        color: #eab308;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 0.8px;
    }
    QLabel[cardTitle="true"] {
        color: #d4a656;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.1px;
    }
    QLabel[muted="true"] {
        color: #8b95ad;
        font-size: 12px;
    }
    QLabel[statusPill="ok"] {
        background-color: rgba(16, 185, 129, 0.12);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.32);
        border-radius: 8px;
        padding: 8px 12px;
        font-size: 12px;
        font-weight: 600;
    }
    QLabel[statusPill="info"] {
        background-color: rgba(56, 189, 248, 0.10);
        color: #7dd3fc;
        border: 1px solid rgba(56, 189, 248, 0.28);
        border-radius: 8px;
        padding: 8px 12px;
        font-size: 12px;
    }
    QLabel[clientsState="connected"] {
        color: #34d399;
        font-size: 11px;
        font-weight: 700;
    }
    QLabel[clientsState="waiting"] {
        color: #7b849b;
        font-size: 11px;
        font-weight: 600;
    }
    QPushButton {
        background-color: #1b1f2d;
        color: #e2e8f0;
        border: 1px solid #2b3146;
        padding: 6px 11px;
        font-weight: 600;
        border-radius: 7px;
        font-size: 12px;
    }
    QPushButton:hover {
        background-color: #24293b;
        border-color: #ea7b35;
        color: #ffffff;
    }
    QPushButton:pressed {
        background-color: #2b221b;
    }
    QPushButton[navBtn="true"] {
        background-color: transparent;
        border: none;
        border-left: 3px solid transparent;
        border-radius: 7px;
        text-align: left;
        padding: 10px 12px;
        font-size: 13px;
        color: #94a3b8;
    }
    QPushButton[navBtn="true"]:hover {
        background-color: #1b1f2c;
        color: #f1f5f9;
    }
    QPushButton[navBtn="true"]:checked {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(185, 28, 28, 0.30), stop:1 rgba(234, 179, 8, 0.04));
        border-left: 3px solid #eab308;
        color: #fef3c7;
        font-weight: 700;
    }
    QPushButton#deployBtn {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #991b1b, stop:1 #dc2626);
        color: #fef3c7;
        border: 1px solid #eab308;
        padding: 8px 16px;
        border-radius: 8px;
        font-weight: 700;
        font-size: 13px;
    }
    QPushButton#deployBtn:hover {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #b91c1c, stop:1 #ef4444);
        border-color: #fde047;
        color: #ffffff;
    }
    QPushButton[accentBtn="true"] {
        background-color: rgba(234, 123, 53, 0.16);
        color: #fb923c;
        border: 1px solid #ea7b35;
    }
    QPushButton[accentBtn="true"]:hover {
        background-color: #ea7b35;
        color: #ffffff;
    }
    QPushButton[okBtn="true"] {
        background-color: rgba(16, 185, 129, 0.14);
        color: #34d399;
        border: 1px solid #10b981;
    }
    QPushButton[okBtn="true"]:hover {
        background-color: #10b981;
        color: #0e1017;
    }
    QPushButton[activeToggle="true"] {
        background-color: rgba(234, 123, 53, 0.22);
        border-color: #f59e0b;
        color: #fb923c;
        font-weight: 700;
    }
    QPushButton#ipBtn {
        background-color: #111521;
        color: #38bdf8;
        border: 1px solid #22324d;
        padding: 5px 8px;
        font-weight: 600;
        border-radius: 6px;
        font-size: 12px;
    }
    QPushButton#ipBtn:hover {
        background-color: #182235;
        border-color: #38bdf8;
        color: #7dd3fc;
    }
    QPushButton#qrBtn {
        background-color: #1f1b33;
        color: #c4b5fd;
        border: 1px solid #4c3b82;
        padding: 6px 8px;
        font-weight: 600;
        border-radius: 6px;
        font-size: 12px;
    }
    QPushButton#qrBtn:hover {
        background-color: #2b2447;
        border-color: #8b5cf6;
        color: #ffffff;
    }
    QPushButton#dangerBtn {
        background-color: #1b1f2d;
        color: #f87171;
        border: 1px solid #3f242c;
    }
    QPushButton#dangerBtn:hover {
        background-color: #3b1c24;
        border-color: #ef4444;
        color: #ffffff;
    }
    QPushButton#flatLink {
        background-color: transparent;
        border: 1px solid transparent;
        color: #94a3b8;
        text-align: center;
        padding: 6px 8px;
        font-size: 12px;
        border-radius: 6px;
    }
    QPushButton#flatLink:hover {
        color: #ffffff;
        background-color: #1b1f2c;
        border-color: #2a3044;
    }
    QPushButton[chipBtn="true"] {
        background-color: transparent;
        color: #7b849b;
        border: 1px solid #252b3d;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 600;
        padding: 2px 8px;
    }
    QPushButton[chipBtn="true"]:hover {
        color: #edf0f7;
        border-color: #ea7b35;
    }
    QPushButton[chipBtn="true"][chipActive="true"] {
        background-color: rgba(234, 123, 53, 0.2);
        color: #fb923c;
        border: 1px solid #ea7b35;
        font-weight: 700;
    }
    QCheckBox {
        background-color: transparent;
        font-size: 13px;
        spacing: 10px;
        padding: 4px 2px;
        color: #edf0f7;
    }
    QCheckBox::indicator {
        width: 18px;
        height: 18px;
        border: 1px solid #353c54;
        background-color: #11141e;
        border-radius: 5px;
    }
    QCheckBox::indicator:checked {
        background-color: #ea7b35;
        border-color: #f59e0b;
    }
    QComboBox, QSpinBox {
        background-color: #11141e;
        color: #f1f5f9;
        border: 1px solid #2b3146;
        padding: 6px 10px;
        font-size: 13px;
        border-radius: 7px;
    }
    QComboBox:hover, QSpinBox:hover {
        border-color: #ea7b35;
    }
    QComboBox QAbstractItemView {
        background-color: #151822;
        color: #f1f5f9;
        selection-background-color: #2c221b;
        selection-color: #fb923c;
        border: 1px solid #2b3146;
    }
    QScrollBar:vertical {
        background: transparent;
        width: 8px;
        margin: 0;
    }
    QScrollBar::handle:vertical {
        background: #2b3146;
        border-radius: 4px;
        min-height: 24px;
    }
    QScrollBar::handle:vertical:hover {
        background: #ea7b35;
    }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
    }
    QMessageBox, QDialog {
        background-color: #151822;
        color: #edf0f7;
    }
"""

ECLIPSE_LIGHT_STYLE = """
    QMainWindow, QWidget#rootBg, QWidget#contentBg, QStackedWidget#contentBg, QScrollArea#settingsScroll {
        background-color: #d7dbe2;
        color: #181c24;
        border: none;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans", sans-serif;
    }
    QWidget {
        color: #181c24;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans", sans-serif;
    }
    QLabel {
        background-color: transparent;
        color: #181c24;
    }
    QFrame#sidebar {
        background-color: #e4e7ed;
        border-right: 1px solid #c3c8d4;
    }
    QFrame#connCard {
        background-color: #dde0e7;
        border: 1px solid #c3c8d4;
        border-top: 2px solid #b91c1c;
        border-radius: 10px;
    }
    QFrame#widgetPalette, QFrame[card="true"] {
        background-color: #e4e7ed;
        border: 1px solid #c3c8d4;
        border-radius: 10px;
    }
    QFrame#canvasFrame {
        background-color: transparent;
        border: none;
    }
    QFrame[divider="true"] {
        background-color: #c8cdd8;
        max-height: 1px;
        min-height: 1px;
        border: none;
    }
    QLabel#brandTitle {
        color: #1c1618;
        font-size: 15px;
        font-weight: 700;
        letter-spacing: 0.4px;
    }
    QLabel#brandDot {
        color: #b91c1c;
        font-size: 19px;
        font-weight: bold;
    }
    QLabel#brandSub {
        color: #9a5b0c;
        font-size: 9px;
        font-weight: 700;
        letter-spacing: 2px;
    }
    QLabel#cultOrnament {
        color: #9ea3af;
        font-size: 10px;
        letter-spacing: 3px;
    }
    QLabel#sectionTitle {
        color: #1c1618;
        font-size: 18px;
        font-weight: 700;
    }
    QLabel#resBadge {
        background-color: #e4e7ed;
        color: #4b5262;
        border: 1px solid #c3c8d4;
        border-radius: 6px;
        font-size: 12px;
        padding: 4px 10px;
    }
    QLabel#pinBadge {
        color: #a64b0a;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 0.8px;
    }
    QLabel[cardTitle="true"] {
        color: #9a3412;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.1px;
    }
    QLabel[muted="true"] {
        color: #525969;
        font-size: 12px;
    }
    QLabel[statusPill="ok"] {
        background-color: #d6ebe0;
        color: #065f46;
        border: 1px solid #86c9a8;
        border-radius: 8px;
        padding: 8px 12px;
        font-size: 12px;
        font-weight: 600;
    }
    QLabel[statusPill="info"] {
        background-color: #d8e7f2;
        color: #075985;
        border: 1px solid #93c5e6;
        border-radius: 8px;
        padding: 8px 12px;
        font-size: 12px;
    }
    QLabel[clientsState="connected"] {
        color: #047857;
        font-size: 11px;
        font-weight: 700;
    }
    QLabel[clientsState="waiting"] {
        color: #525969;
        font-size: 11px;
        font-weight: 600;
    }
    QPushButton {
        background-color: #dcdfe6;
        color: #1e2430;
        border: 1px solid #b8becb;
        padding: 6px 11px;
        font-weight: 600;
        border-radius: 7px;
        font-size: 12px;
    }
    QPushButton:hover {
        background-color: #efe2d8;
        border-color: #c2410c;
        color: #9a3412;
    }
    QPushButton:pressed {
        background-color: #e6d2c3;
    }
    QPushButton[navBtn="true"] {
        background-color: transparent;
        border: none;
        border-left: 3px solid transparent;
        border-radius: 7px;
        text-align: left;
        padding: 10px 12px;
        font-size: 13px;
        color: #424959;
    }
    QPushButton[navBtn="true"]:hover {
        background-color: #d7dbe3;
        color: #181c24;
    }
    QPushButton[navBtn="true"]:checked {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(185, 28, 28, 0.16), stop:1 rgba(217, 119, 6, 0.03));
        border-left: 3px solid #b91c1c;
        color: #881313;
        font-weight: 700;
    }
    QPushButton#deployBtn {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #991b1b, stop:1 #dc2626);
        color: #f8f4ef;
        border: 1px solid #d97706;
        padding: 8px 16px;
        border-radius: 8px;
        font-weight: 700;
        font-size: 13px;
    }
    QPushButton#deployBtn:hover {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7f1d1d, stop:1 #b91c1c);
        border-color: #f59e0b;
        color: #ffffff;
    }
    QPushButton[accentBtn="true"] {
        background-color: #efe0d4;
        color: #9a3412;
        border: 1px solid #d97706;
    }
    QPushButton[accentBtn="true"]:hover {
        background-color: #c2410c;
        color: #ffffff;
        border-color: #c2410c;
    }
    QPushButton[okBtn="true"] {
        background-color: #d4e8dd;
        color: #065f46;
        border: 1px solid #34a87a;
    }
    QPushButton[okBtn="true"]:hover {
        background-color: #059669;
        color: #ffffff;
    }
    QPushButton[activeToggle="true"] {
        background-color: #efe0d4;
        border-color: #c2410c;
        color: #9a3412;
        font-weight: 700;
    }
    QPushButton#ipBtn {
        background-color: #d7e4ef;
        color: #075985;
        border: 1px solid #9cc2dc;
        padding: 5px 8px;
        font-weight: 600;
        border-radius: 6px;
        font-size: 12px;
    }
    QPushButton#ipBtn:hover {
        background-color: #c8dced;
        border-color: #0284c7;
        color: #0c4a6e;
    }
    QPushButton#qrBtn {
        background-color: #e0dcf0;
        color: #5b21b6;
        border: 1px solid #bfb4e6;
        padding: 6px 8px;
        font-weight: 600;
        border-radius: 6px;
        font-size: 12px;
    }
    QPushButton#qrBtn:hover {
        background-color: #d4cdf0;
        border-color: #7c3aed;
        color: #4c1d95;
    }
    QPushButton#dangerBtn {
        background-color: #e4e7ed;
        color: #b91c1c;
        border: 1px solid #d8a6a6;
    }
    QPushButton#dangerBtn:hover {
        background-color: #edd8d8;
        border-color: #b91c1c;
        color: #991b1b;
    }
    QPushButton#flatLink {
        background-color: transparent;
        border: 1px solid transparent;
        color: #424959;
        text-align: center;
        padding: 6px 8px;
        font-size: 12px;
        border-radius: 6px;
    }
    QPushButton#flatLink:hover {
        color: #181c24;
        background-color: #d7dbe3;
        border-color: #c3c8d4;
    }
    QPushButton[chipBtn="true"] {
        background-color: transparent;
        color: #525969;
        border: 1px solid #b8becb;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 600;
        padding: 2px 8px;
    }
    QPushButton[chipBtn="true"]:hover {
        color: #181c24;
        border-color: #c2410c;
    }
    QPushButton[chipBtn="true"][chipActive="true"] {
        background-color: #efe0d4;
        color: #9a3412;
        border: 1px solid #c2410c;
        font-weight: 700;
    }
    QCheckBox {
        background-color: transparent;
        font-size: 13px;
        spacing: 10px;
        padding: 4px 2px;
        color: #181c24;
    }
    QCheckBox::indicator {
        width: 18px;
        height: 18px;
        border: 1px solid #a8afbe;
        background-color: #dcdfe6;
        border-radius: 5px;
    }
    QCheckBox::indicator:checked {
        background-color: #c2410c;
        border-color: #9a3412;
    }
    QComboBox, QSpinBox {
        background-color: #dcdfe6;
        color: #181c24;
        border: 1px solid #b8becb;
        padding: 6px 10px;
        font-size: 13px;
        border-radius: 7px;
    }
    QComboBox:hover, QSpinBox:hover {
        border-color: #c2410c;
    }
    QComboBox QAbstractItemView {
        background-color: #e4e7ed;
        color: #181c24;
        selection-background-color: #efe0d4;
        selection-color: #9a3412;
        border: 1px solid #b8becb;
    }
    QScrollBar:vertical {
        background: transparent;
        width: 8px;
        margin: 0;
    }
    QScrollBar::handle:vertical {
        background: #b5bcc9;
        border-radius: 4px;
        min-height: 24px;
    }
    QScrollBar::handle:vertical:hover {
        background: #c2410c;
    }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
    }
    QMessageBox, QDialog {
        background-color: #e4e7ed;
        color: #181c24;
    }
"""

def get_app_stylesheet():
    return ECLIPSE_LIGHT_STYLE if APP_CONFIG.get("ui_mode", "dark") == "light" else ECLIPSE_DARK_STYLE

def apply_windows_titlebar_theme(widget, is_dark=None):
    """Синхронизирует цвет системного заголовка окна Windows 10/11 с тёмной/светлой темой."""
    if not IS_WINDOWS or widget is None:
        return
    try:
        if is_dark is None:
            is_dark = (APP_CONFIG.get("ui_mode", "dark") != "light")
        hwnd = int(widget.winId())
        dwmapi = ctypes.windll.dwmapi
        dark_val = ctypes.c_int(1 if is_dark else 0)
        # DWMWA_USE_IMMERSIVE_DARK_MODE (20 на Win10 2004+/Win11, 19 на старых сборках Win10)
        res = dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark_val), ctypes.sizeof(dark_val))
        if res != 0:
            dwmapi.DwmSetWindowAttribute(hwnd, 19, ctypes.byref(dark_val), ctypes.sizeof(dark_val))
        # DWMWA_CAPTION_COLOR (35, Windows 11): формат COLORREF = 0x00BBGGRR
        caption_bgr = ctypes.c_uint32(0x001A1212 if is_dark else 0x00E2DBD7)
        dwmapi.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(caption_bgr), ctypes.sizeof(caption_bgr))
    except Exception:
        pass

def get_theme_title(w_type, theme=None, lang=None):
    t = theme or APP_CONFIG.get("theme", "cult")
    l = lang or APP_CONFIG.get("language", "ru")
    lang_dict = ALL_LANGUAGES.get(l, ALL_LANGUAGES.get("ru", {}))
    theme_dict = lang_dict.get("theme_titles", {}).get(t, {})
    title = theme_dict.get(w_type)
    if title:
        return title
    return ALL_LANGUAGES.get("ru", {}).get("theme_titles", {}).get("cult", {}).get(w_type, w_type.upper())

WINRT_AVAILABLE = False
if IS_WINDOWS:
    try:
        from winrt.windows.ui.notifications.management import (
            UserNotificationListener,
            UserNotificationListenerAccessStatus
        )
        from winrt.windows.ui.notifications import NotificationKinds
        WINRT_AVAILABLE = True
    except ImportError:
        WINRT_AVAILABLE = False

# --- КОНФИГУРАЦИЯ ---
DEFAULT_CONFIG = {
    "pin": str(random.randint(1000, 9999)),
    "screen_w": 640,
    "screen_h": 360,
    "notify_telegram": True,
    "notify_discord": True,
    "notify_steam": True,
    "selected_ip": None,
    "language": "ru",
    "theme": "cult",
    "font": "auto",
    "ui_mode": "dark",
    "dimmer": 100,
    "oled_shift": False,
    "oled_black": False,
    "onboarding_done": False
}

def get_widget_qfont(point_size, bold=True):
    point_size = max(1, int(point_size))
    font_key = APP_CONFIG.get("font", "auto")
    if font_key == "auto":
        cur_theme = APP_CONFIG.get("theme", "cult")
        if cur_theme == "minecraft":
            font_key = "minecraft"
        elif cur_theme in ("twilight", "crimson", "eclipse"):
            font_key = "sans"
        else:
            font_key = "serif"

    weight = QFont.Weight.Bold if bold else QFont.Weight.Normal
    if font_key == "mono":
        family = "DejaVu Sans Mono" if IS_LINUX else "Courier New"
        f = QFont(family, point_size, weight)
        f.setStyleHint(QFont.StyleHint.Monospace)
        return f
    elif font_key == "minecraft":
        family = "DejaVu Sans Mono" if IS_LINUX else "Consolas"
        f = QFont(family, point_size, QFont.Weight.Black)
        f.setStyleHint(QFont.StyleHint.Monospace)
        f.setCapitalization(QFont.Capitalization.AllUppercase)
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1.5)
        return f
    elif font_key == "display":
        family = "DejaVu Sans Condensed" if IS_LINUX else "Impact"
        f = QFont(family, point_size, QFont.Weight.Black)
        f.setStretch(QFont.Stretch.Condensed)
        f.setCapitalization(QFont.Capitalization.AllUppercase)
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1.0)
        return f
    elif font_key == "iphone_bold":
        family = "Noto Sans Black" if IS_LINUX else "Arial Rounded MT Bold"
        f = QFont(family, point_size, QFont.Weight.Black)
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, -0.5)
        return f
    elif font_key == "ultra_bold":
        family = "Noto Sans Black" if IS_LINUX else "Arial Black"
        f = QFont(family, point_size, QFont.Weight.Black)
        f.setCapitalization(QFont.Capitalization.AllUppercase)
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 0.8)
        return f
    elif font_key == "smooth":
        family = "Cantarell" if IS_LINUX else "Verdana"
        f = QFont(family, point_size, QFont.Weight.Medium if bold else QFont.Weight.Normal)
        f.setStretch(QFont.Stretch.Expanded)
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 0.6)
        return f
    elif font_key == "thin":
        family = "Noto Sans Light" if IS_LINUX else "Segoe UI Light"
        f = QFont(family, point_size, QFont.Weight.Thin)
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 2.2)
        return f
    elif font_key == "elegant":
        family = "DejaVu Serif" if IS_LINUX else "Palatino Linotype"
        f = QFont(family, point_size, QFont.Weight.DemiBold if bold else QFont.Weight.Normal)
        f.setItalic(True)
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 0.8)
        return f
    elif font_key == "sans":
        family = "Noto Sans" if IS_LINUX else "Segoe UI"
        return QFont(family, point_size, weight)
    else:
        family = "DejaVu Serif" if IS_LINUX else "Georgia"
        return QFont(family, point_size, weight)

def load_config():
    cfg = DEFAULT_CONFIG.copy()
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                cfg.update(json.load(f))
        except Exception:
            pass
    else:
        save_config(cfg)
    return cfg

def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Ошибка сохранения конфигурации: {e}")

APP_CONFIG = load_config()

# --- ОПРЕДЕЛЕНИЕ СЕТЕВЫХ АДАПТЕРОВ И IP ---
VIRTUAL_ADAPTER_KEYWORDS = [
    "virtual", "vmware", "vbox", "radmin", "hamachi", "vethernet",
    "tap", "tun", "wsl", "loopback", "pseudo", "bluetooth", "hyper-v", "pcap"
]

def is_virtual_adapter(name):
    name_low = name.lower()
    return any(kw in name_low for kw in VIRTUAL_ADAPTER_KEYWORDS)

def get_network_adapters():
    """
    Возвращает список адаптеров: [{'name': str, 'ip': str, 'is_virtual': bool, 'is_primary': bool}]
    Игнорирует loopback, APIPA (169.254.x.x) и неактивные интерфейсы.
    """
    adapters = []
    primary_ip = None

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        s.connect(("8.8.8.8", 80))
        primary_ip = s.getsockname()[0]
        s.close()
    except Exception:
        primary_ip = None

    try:
        stats_map = psutil.net_if_stats()
        addrs_map = psutil.net_if_addrs()

        for iface_name, addrs in addrs_map.items():
            stats = stats_map.get(iface_name)
            is_up = stats.isup if stats else True
            if not is_up:
                continue

            for addr in addrs:
                if addr.family == socket.AF_INET:
                    ip = addr.address
                    if ip.startswith("127.") or ip.startswith("169.254."):
                        continue
                    is_virt = is_virtual_adapter(iface_name)
                    is_prim = (ip == primary_ip) if primary_ip else (not is_virt)
                    adapters.append({
                        "name": iface_name,
                        "ip": ip,
                        "is_virtual": is_virt,
                        "is_primary": is_prim
                    })
    except Exception as e:
        print(f"Ошибка получения сетевых адаптеров: {e}")

    adapters.sort(key=lambda a: (a["is_virtual"], not a["is_primary"]))

    if not adapters:
        adapters.append({
            "name": "Локальный (Loopback)",
            "ip": "127.0.0.1",
            "is_virtual": False,
            "is_primary": True
        })

    return adapters

def get_current_ip():
    adapters = get_network_adapters()
    selected_ip = APP_CONFIG.get("selected_ip")
    if selected_ip:
        for a in adapters:
            if a["ip"] == selected_ip:
                return a["ip"]
    for a in adapters:
        if a["is_primary"] and not a["is_virtual"]:
            return a["ip"]
    for a in adapters:
        if not a["is_virtual"]:
            return a["ip"]
    return adapters[0]["ip"]

# --- ДИАЛОГ С QR-КОДОМ ДЛЯ БЫСТРОГО ВХОДА ---
class QRCodeDialog(QDialog):
    def __init__(self, parent, ip, pin):
        super().__init__(parent)
        self.setWindowTitle(tr("qr_title"))
        self.setFixedSize(380, 520)
        is_light = (APP_CONFIG.get("ui_mode", "dark") == "light")
        bg = "#e4e7ed" if is_light else "#151822"
        card_bg = "#d7dbe2" if is_light else "#11141e"
        border = "#b8becb" if is_light else "#252b3d"
        text = "#181c24" if is_light else "#edf0f7"
        muted = "#525969" if is_light else "#8b95ad"
        accent = "#c2410c" if is_light else "#f59e0b"
        link_col = "#075985" if is_light else "#38bdf8"
        btn_bg = "#dcdfe6" if is_light else "#1b1f2d"
        btn_hover = "#efe0d4" if is_light else "#24293b"

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {bg};
                color: {text};
                font-family: "Segoe UI", Roboto, "Noto Sans", sans-serif;
            }}
            QLabel {{ color: {text}; background: transparent; }}
            QFrame#qrInfoBox {{
                background-color: {card_bg};
                border: 1px solid {border};
                border-radius: 10px;
            }}
            QPushButton {{
                background-color: {btn_bg};
                color: {text};
                border: 1px solid {border};
                padding: 7px 14px;
                font-weight: 600;
                border-radius: 7px;
                font-size: 12px;
            }}
            QPushButton:hover {{
                background-color: {btn_hover};
                border-color: {accent};
                color: {accent};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(10)

        title = QLabel("♛  " + tr("qr_header"))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"font-size: 17px; color: {text}; font-weight: 700;")
        layout.addWidget(title)

        subtitle = QLabel(tr("qr_sub"))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet(f"font-size: 12px; color: {muted};")
        layout.addWidget(subtitle)

        qr_container = QLabel()
        qr_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        qr_container.setFixedSize(220, 220)
        qr_container.setStyleSheet(f"background-color: #ffffff; border: 2px solid {accent}; border-radius: 10px; padding: 6px;")

        full_url = f"http://{ip}:8888/?pin={pin}"
        try:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_M,
                box_size=6,
                border=1
            )
            qr.add_data(full_url)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            pix = QPixmap()
            pix.loadFromData(buf.getvalue(), "PNG")
            qr_container.setPixmap(pix.scaled(204, 204, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        except Exception as e:
            qr_container.setText(f"Ошибка QR: {e}")
            qr_container.setStyleSheet("background-color: #241d24; color: #ff5555; border-radius: 10px;")

        layout.addWidget(qr_container, alignment=Qt.AlignmentFlag.AlignCenter)

        info_box = QFrame()
        info_box.setObjectName("qrInfoBox")
        ib_layout = QVBoxLayout(info_box)
        ib_layout.setContentsMargins(14, 12, 14, 12)
        ib_layout.setSpacing(6)

        manual_lbl = QLabel(tr("qr_manual"))
        manual_lbl.setStyleSheet(f"font-size: 11px; color: {muted}; font-weight: 600;")
        ib_layout.addWidget(manual_lbl)

        self.url_label = QLabel(f"http://{ip}:8888")
        self.url_label.setStyleSheet(f"font-size: 13px; color: {link_col}; font-weight: 700;")
        ib_layout.addWidget(self.url_label)

        pin_row = QHBoxLayout()
        pin_lbl = QLabel(f"PIN: {pin}")
        pin_lbl.setStyleSheet(f"font-size: 15px; color: {accent}; font-weight: 700; letter-spacing: 0.8px;")
        pin_row.addWidget(pin_lbl)

        btn_copy_url = QPushButton(tr("btn_copy_link"))
        btn_copy_url.setStyleSheet("font-size: 11px; padding: 5px 10px;")
        btn_copy_url.clicked.connect(lambda: self.copy_link(full_url, btn_copy_url))
        pin_row.addStretch()
        pin_row.addWidget(btn_copy_url)
        ib_layout.addLayout(pin_row)

        layout.addWidget(info_box)

        btn_close = QPushButton(tr("btn_close"))
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignmentFlag.AlignCenter)
        apply_windows_titlebar_theme(self, is_dark=not is_light)

    def copy_link(self, url, btn):
        QApplication.clipboard().setText(url)
        btn.setText(tr("btn_copied"))
        QTimer.singleShot(1500, lambda: btn.setText(tr("btn_copy_link")))

authenticated_phones = set()
ws_loop = None
current_layout_json = None
registered_apps = {}

# --- АВТОЗАПУСК: WINDOWS (РЕЕСТР) И LINUX (SYSTEMD --USER) ---
def get_autostart_command():
    if getattr(sys, 'frozen', False):
        return f'"{sys.executable}"'
    python_exe = sys.executable
    if IS_WINDOWS and python_exe.lower().endswith("python.exe"):
        pythonw_exe = python_exe[:-10] + "pythonw.exe"
        if os.path.exists(pythonw_exe):
            python_exe = pythonw_exe
    script_path = os.path.abspath(__file__)
    return f'"{python_exe}" "{script_path}"'

def get_systemd_service_path():
    config_home = os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config"))
    return os.path.join(config_home, "systemd", "user", "cult-altar.service")

def is_systemd_autostart_enabled():
    svc_path = get_systemd_service_path()
    if not os.path.exists(svc_path):
        return False
    try:
        res = subprocess.run(
            ["systemctl", "--user", "is-enabled", "cult-altar.service"],
            capture_output=True, text=True, timeout=2.0
        )
        return "enabled" in res.stdout
    except Exception:
        return os.path.exists(svc_path)

def set_systemd_autostart(enable):
    svc_path = get_systemd_service_path()
    svc_dir = os.path.dirname(svc_path)
    try:
        if enable:
            os.makedirs(svc_dir, exist_ok=True)
            if getattr(sys, 'frozen', False):
                exec_cmd = f'"{sys.executable}" --headless'
            else:
                exec_cmd = f'"{sys.executable}" "{os.path.abspath(__file__)}" --headless'
            work_dir = BASE_DIR
            content = f"""[Unit]
Description=Cult Altar Dashboard Server
After=network.target sound.target

[Service]
Type=simple
ExecStart={exec_cmd}
WorkingDirectory={work_dir}
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
"""
            with open(svc_path, "w", encoding="utf-8") as f:
                f.write(content)
            subprocess.run(["systemctl", "--user", "daemon-reload"], timeout=3.0)
            subprocess.run(["systemctl", "--user", "enable", "--now", "cult-altar.service"], timeout=3.0)
            return True
        else:
            if os.path.exists(svc_path):
                subprocess.run(["systemctl", "--user", "disable", "--now", "cult-altar.service"], timeout=3.0)
                try:
                    os.remove(svc_path)
                except OSError:
                    pass
                subprocess.run(["systemctl", "--user", "daemon-reload"], timeout=3.0)
            return True
    except Exception as e:
        print(f"Ошибка управления службой systemd: {e}")
        return False

def is_autostart_enabled():
    if IS_WINDOWS:
        if not winreg:
            return False
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0, winreg.KEY_READ
            )
            val, _ = winreg.QueryValueEx(key, AUTOSTART_REG_NAME)
            winreg.CloseKey(key)
            return bool(val)
        except Exception:
            return False
    elif IS_LINUX:
        return is_systemd_autostart_enabled()
    return False

def set_autostart(enable):
    if IS_WINDOWS:
        if not winreg:
            return False
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0, winreg.KEY_SET_VALUE
            )
            if enable:
                winreg.SetValueEx(key, AUTOSTART_REG_NAME, 0, winreg.REG_SZ, get_autostart_command())
            else:
                try:
                    winreg.DeleteValue(key, AUTOSTART_REG_NAME)
                except FileNotFoundError:
                    pass
            winreg.CloseKey(key)
            return True
        except Exception as e:
            print(f"Ошибка автозапуска: {e}")
            return False
    elif IS_LINUX:
        return set_systemd_autostart(enable)
    return False

# --- ИНТЕГРАЦИЯ СО STEAM DECK И STEAM GAMING MODE (SHORTCUTS.VDF) ---
def parse_shortcuts_vdf(data: bytes):
    """Парсинг бинарного формата Steam KeyValues (shortcuts.vdf)."""
    offset = 0
    length = len(data)

    def read_string():
        nonlocal offset
        end = data.find(b'\x00', offset)
        if end == -1:
            res = data[offset:].decode("utf-8", errors="replace")
            offset = length
            return res
        res = data[offset:end].decode("utf-8", errors="replace")
        offset = end + 1
        return res

    def parse_map():
        nonlocal offset
        result = {}
        while offset < length:
            type_byte = data[offset]
            offset += 1
            if type_byte == 0x08:
                break
            key = read_string()
            if type_byte == 0x00:
                result[key] = parse_map()
            elif type_byte == 0x01:
                result[key] = read_string()
            elif type_byte == 0x02:
                val = struct.unpack_from('<i', data, offset)[0]
                offset += 4
                result[key] = val
        return result

    if not data or data[0] != 0x00:
        return {}
    offset += 1
    root_name = read_string()
    if root_name.lower() == "shortcuts":
        return parse_map()
    return {}

def serialize_shortcuts_vdf(shortcuts_dict: dict) -> bytes:
    """Сериализация словаря в бинарный формат Steam KeyValues (shortcuts.vdf)."""
    buf = bytearray()

    def write_string(s: str):
        buf.extend(s.encode("utf-8"))
        buf.append(0x00)

    def write_map(m: dict):
        for k, v in m.items():
            if isinstance(v, dict):
                buf.append(0x00)
                write_string(str(k))
                write_map(v)
            elif isinstance(v, str):
                buf.append(0x01)
                write_string(str(k))
                write_string(v)
            elif isinstance(v, int):
                buf.append(0x02)
                write_string(str(k))
                buf.extend(struct.pack('<i', v))
        buf.append(0x08)

    buf.append(0x00)
    write_string("shortcuts")
    write_map(shortcuts_dict)
    buf.append(0x08)
    return bytes(buf)

def find_steam_shortcuts_paths():
    """Поиск путей shortcuts.vdf для зарегистрированных пользователей Steam."""
    candidates = []
    if IS_LINUX:
        home = os.path.expanduser("~")
        search_roots = [
            os.path.join(home, ".steam", "steam", "userdata"),
            os.path.join(home, ".local", "share", "Steam", "userdata"),
            os.path.join(home, ".var", "app", "com.valvesoftware.Steam", ".steam", "steam", "userdata")
        ]
        for root in search_roots:
            if os.path.exists(root):
                for user_id in os.listdir(root):
                    cfg_dir = os.path.join(root, user_id, "config")
                    vdf_file = os.path.join(cfg_dir, "shortcuts.vdf")
                    if os.path.exists(cfg_dir):
                        candidates.append(vdf_file)
    elif IS_WINDOWS:
        prog_roots = [
            r"C:\Program Files (x86)\Steam\userdata",
            r"C:\Program Files\Steam\userdata"
        ]
        for root in prog_roots:
            if os.path.exists(root):
                for user_id in os.listdir(root):
                    cfg_dir = os.path.join(root, user_id, "config")
                    vdf_file = os.path.join(cfg_dir, "shortcuts.vdf")
                    if os.path.exists(cfg_dir):
                        candidates.append(vdf_file)
    return candidates

def add_to_steam_gaming_mode():
    """Добавляет Cult Altar Dashboard в библиотеку сторонних игр Steam для Steam Deck / SteamOS."""
    vdf_paths = find_steam_shortcuts_paths()
    if not vdf_paths:
        return False, "steam_not_found"

    if getattr(sys, 'frozen', False):
        exe_path = f'"{sys.executable}"'
        start_dir = f'"{BASE_DIR}"'
    else:
        exe_path = f'"{sys.executable}"'
        start_dir = f'"{BASE_DIR}"'

    app_name = "Cult Altar Dashboard"
    crc = zlib.crc32((exe_path + app_name).encode('utf-8')) | 0x80000000
    app_id = struct.unpack('<i', struct.pack('<I', crc))[0]

    ico_path = os.path.join(BASE_DIR, "cult_altar.ico")
    if not os.path.exists(ico_path):
        ico_path = get_resource_path("cult_altar.ico")
    if not os.path.exists(ico_path):
        ico_path = ""

    launch_opts = f'"{os.path.abspath(__file__)}"' if not getattr(sys, 'frozen', False) else ""

    success_count = 0
    for vdf_file in vdf_paths:
        try:
            shortcuts = {}
            if os.path.exists(vdf_file):
                with open(vdf_file, "rb") as f:
                    shortcuts = parse_shortcuts_vdf(f.read())

            entry_idx = None
            for idx_str, entry in shortcuts.items():
                if isinstance(entry, dict) and entry.get("AppName") == app_name:
                    entry_idx = idx_str
                    break

            if entry_idx is None:
                existing_indices = [int(k) for k in shortcuts.keys() if k.isdigit()]
                entry_idx = str(max(existing_indices) + 1 if existing_indices else 0)

            shortcuts[entry_idx] = {
                "appid": app_id,
                "AppName": app_name,
                "Exe": exe_path,
                "StartDir": start_dir,
                "icon": ico_path,
                "ShortcutPath": "",
                "LaunchOptions": launch_opts,
                "IsHidden": 0,
                "AllowDesktopConfig": 1,
                "AllowOverlay": 1,
                "OpenVR": 0,
                "Devkit": 0,
                "DevkitGameID": "",
                "DevkitOverrideAppID": 0,
                "LastPlayTime": 0,
                "FlatpakAppID": "",
                "tags": {}
            }

            serialized = serialize_shortcuts_vdf(shortcuts)
            with open(vdf_file, "wb") as f:
                f.write(serialized)
            success_count += 1
        except Exception as e:
            print(f"Ошибка записи в {vdf_file}: {e}")

    return (success_count > 0), ("ok" if success_count > 0 else "steam_write_error")

# --- КРОССПЛАТФОРМЕННЫЙ ЗАПУСК ПРИЛОЖЕНИЙ И ФАЙЛОВ ---
def launch_application(app_path):
    """
    Кроссплатформенный запуск приложений, игр Steam и файлов.
    Windows: os.startfile
    Linux / SteamOS: xdg-open или subprocess.Popen (поддерживает steam://, .desktop, bin)
    """
    if not app_path:
        return
    try:
        if IS_WINDOWS:
            os.startfile(app_path)
        elif IS_LINUX:
            if app_path.startswith("steam://") or app_path.startswith("http://") or app_path.startswith("https://"):
                if shutil.which("xdg-open"):
                    subprocess.Popen(["xdg-open", app_path])
                elif shutil.which("steam"):
                    subprocess.Popen(["steam", app_path])
            elif os.path.exists(app_path):
                if app_path.lower().endswith(".desktop"):
                    if shutil.which("gio"):
                        subprocess.Popen(["gio", "launch", app_path])
                    elif shutil.which("kioclient"):
                        subprocess.Popen(["kioclient", "exec", app_path])
                    elif shutil.which("kioclient5"):
                        subprocess.Popen(["kioclient5", "exec", app_path])
                    else:
                        exec_cmd = None
                        with open(app_path, "r", encoding="utf-8", errors="ignore") as f:
                            for line in f:
                                if line.startswith("Exec="):
                                    exec_cmd = line.split("=", 1)[1].strip()
                                    break
                        if exec_cmd:
                            parts = [p for p in shlex.split(exec_cmd) if not p.startswith("%")]
                            if parts:
                                subprocess.Popen(parts)
                elif os.access(app_path, os.X_OK) and not os.path.isdir(app_path):
                    subprocess.Popen([app_path])
                elif shutil.which("xdg-open"):
                    subprocess.Popen(["xdg-open", app_path])
                else:
                    subprocess.Popen(["sh", app_path])
            else:
                if shutil.which("xdg-open"):
                    subprocess.Popen(["xdg-open", app_path])
                else:
                    subprocess.Popen(app_path.split())
    except Exception as e:
        print(f"Ошибка запуска приложения '{app_path}': {e}")

# --- ОПТИМИЗИРОВАННОЕ УПРАВЛЕНИЕ МЕДИА И SPOTIFY (WINDOWS И LINUX) ---
if IS_WINDOWS and ctypes:
    user32 = ctypes.windll.user32
    WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
else:
    user32 = None
    WNDENUMPROC = None

MEDIA_KEYS = {
    "vol_mute": 0xAD,
    "vol_down": 0xAE,
    "vol_up": 0xAF,
    "next": 0xB0,
    "prev": 0xB1,
    "play_pause": 0xB3
}

def linux_volume_control(cmd):
    """
    Управление громкостью на Linux (SteamOS / PipeWire / PulseAudio / ALSA).
    Поддерживает wpctl (Steam Deck WirePlumber), pactl (PulseAudio), amixer (ALSA).
    """
    # 1. wpctl (Steam Deck SteamOS 3.x / PipeWire default)
    if shutil.which("wpctl"):
        try:
            if cmd == "vol_up":
                subprocess.Popen(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", "5%+"])
                return
            elif cmd == "vol_down":
                subprocess.Popen(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", "5%-"])
                return
            elif cmd == "vol_mute":
                subprocess.Popen(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "toggle"])
                return
        except Exception:
            pass

    # 2. pactl (PulseAudio)
    if shutil.which("pactl"):
        try:
            if cmd == "vol_up":
                subprocess.Popen(["pactl", "set-sink-volume", "@DEFAULT_SINK@", "+5%"])
                return
            elif cmd == "vol_down":
                subprocess.Popen(["pactl", "set-sink-volume", "@DEFAULT_SINK@", "-5%"])
                return
            elif cmd == "vol_mute":
                subprocess.Popen(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "toggle"])
                return
        except Exception:
            pass

    # 3. amixer (ALSA)
    if shutil.which("amixer"):
        try:
            if cmd == "vol_up":
                subprocess.Popen(["amixer", "-q", "sset", "Master", "5%+"])
            elif cmd == "vol_down":
                subprocess.Popen(["amixer", "-q", "sset", "Master", "5%-"])
            elif cmd == "vol_mute":
                subprocess.Popen(["amixer", "-q", "sset", "Master", "toggle"])
        except Exception:
            pass

def linux_media_control(cmd):
    """
    Управление воспроизведением медиа (Spotify / плееры) на Linux через playerctl или D-Bus.
    """
    action_map = {
        "play_pause": "play-pause",
        "next": "next",
        "prev": "previous"
    }
    action = action_map.get(cmd)
    if not action:
        return

    if shutil.which("playerctl"):
        try:
            subprocess.Popen(["playerctl", action])
            return
        except Exception:
            pass

    # Fallback на D-Bus через dbus-send
    dbus_method_map = {
        "play-pause": "PlayPause",
        "next": "Next",
        "previous": "Previous"
    }
    method = dbus_method_map.get(action)
    if method and shutil.which("dbus-send"):
        try:
            subprocess.Popen([
                "dbus-send", "--type=method_call",
                "--dest=org.mpris.MediaPlayer2.spotify",
                "/org/mpris/MediaPlayer2",
                f"org.mpris.MediaPlayer2.Player.{method}"
            ])
        except Exception:
            pass

def press_media_key(cmd):
    if IS_WINDOWS and user32:
        vk = MEDIA_KEYS.get(cmd)
        if vk:
            user32.keybd_event(vk, 0, 0, 0)
            user32.keybd_event(vk, 0, 2, 0)
    elif IS_LINUX:
        if cmd in ("vol_mute", "vol_down", "vol_up"):
            linux_volume_control(cmd)
        elif cmd in ("next", "prev", "play_pause"):
            linux_media_control(cmd)

def get_linux_media_track():
    """Чтение текущего трека в Linux через playerctl или D-Bus MPRIS (Spotify / SteamOS)."""
    if shutil.which("playerctl"):
        try:
            result = subprocess.run(
                ["playerctl", "metadata", "--format", "{{ artist }} - {{ title }}"],
                capture_output=True, text=True, timeout=1.0
            )
            title = result.stdout.strip()
            if title and " - " in title:
                return title
            status_res = subprocess.run(["playerctl", "status"], capture_output=True, text=True, timeout=1.0)
            status = status_res.stdout.strip().lower()
            if status == "paused":
                return "На паузе"
            elif status == "playing":
                return "Воспроизведение"
        except Exception:
            pass

    if shutil.which("dbus-send"):
        try:
            st_res = subprocess.run(
                [
                    "dbus-send", "--session", "--print-reply",
                    "--dest=org.mpris.MediaPlayer2.spotify",
                    "/org/mpris/MediaPlayer2",
                    "org.freedesktop.DBus.Properties.Get",
                    "string:org.mpris.MediaPlayer2.Player",
                    "string:PlaybackStatus"
                ],
                capture_output=True, text=True, timeout=1.0
            )
            if st_res.returncode == 0:
                status_m = re.search(r'string\s+"([^"]+)"', st_res.stdout)
                status = status_m.group(1).lower() if status_m else ""
                if status == "paused":
                    return "На паузе"

                meta_res = subprocess.run(
                    [
                        "dbus-send", "--session", "--print-reply",
                        "--dest=org.mpris.MediaPlayer2.spotify",
                        "/org/mpris/MediaPlayer2",
                        "org.freedesktop.DBus.Properties.Get",
                        "string:org.mpris.MediaPlayer2.Player",
                        "string:Metadata"
                    ],
                    capture_output=True, text=True, timeout=1.0
                )
                if meta_res.returncode == 0:
                    meta_out = meta_res.stdout
                    artist_block = re.search(r'string\s+"xesam:artist"\s+variant\s+array\s+\[(.*?)\]', meta_out, re.S)
                    artists = re.findall(r'string\s+"((?:\\.|[^"\\])*)"', artist_block.group(1)) if artist_block else []
                    title_m = re.search(r'string\s+"xesam:title"\s+variant\s+string\s+"((?:\\.|[^"\\])*)"', meta_out)
                    artist_str = ", ".join(a.replace('\\"', '"') for a in artists if a)
                    title_str = title_m.group(1).replace('\\"', '"') if title_m else ""
                    if artist_str and title_str:
                        return f"{artist_str} - {title_str}"
                    elif title_str:
                        return title_str
                if status == "playing":
                    return "Воспроизведение"
        except Exception:
            pass

    return "Spotify не запущен"

_cached_spotify_pids = set()
_last_pid_scan_time = 0.0

def get_spotify_track():
    """Чтение трека Spotify (кроссплатформенно: Windows через WinAPI, Linux через playerctl)."""
    if IS_LINUX:
        return get_linux_media_track()
    elif not IS_WINDOWS or not user32:
        return "Spotify не запущен"

    global _cached_spotify_pids, _last_pid_scan_time
    now = time.time()

    alive_pids = {pid for pid in _cached_spotify_pids if psutil.pid_exists(pid)}
    if not alive_pids and (now - _last_pid_scan_time > 6.0):
        _last_pid_scan_time = now
        found = set()
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if proc.info['name'] and proc.info['name'].lower() == 'spotify.exe':
                    found.add(proc.info['pid'])
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        _cached_spotify_pids = found
        alive_pids = found
    else:
        _cached_spotify_pids = alive_pids

    if not alive_pids:
        return "Spotify не запущен"

    found_title = None

    def enum_windows_proc(hwnd, lParam):
        nonlocal found_title
        if user32.IsWindowVisible(hwnd):
            pid = ctypes.c_ulong()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if pid.value in alive_pids:
                length = user32.GetWindowTextLengthW(hwnd)
                if length > 0:
                    buff = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(hwnd, buff, length + 1)
                    title = buff.value
                    if title not in ("Spotify", "Spotify Free", "Spotify Premium") and " - " in title:
                        found_title = title
                        return False
        return True

    user32.EnumWindows(WNDENUMPROC(enum_windows_proc), 0)
    return found_title if found_title else "На паузе"

_temp_cache = (None, None)
_last_temp_time = 0.0

def get_system_temperatures():
    """Кроссплатформенное чтение температур CPU и GPU (с кэшем на 4 сек)."""
    global _temp_cache, _last_temp_time
    now = time.time()
    if now - _last_temp_time < 4.0:
        return _temp_cache

    cpu_t = None
    gpu_t = None

    if IS_LINUX:
        try:
            temps = psutil.sensors_temperatures() or {}
            for key in ("k10temp", "coretemp", "zenpower", "cpu_thermal", "acpitz"):
                entries = temps.get(key)
                if entries:
                    vals = [e.current for e in entries if e.current and 0 < e.current < 130]
                    if vals:
                        cpu_t = int(round(max(vals)))
                        break
            for key in ("amdgpu", "radeon", "nouveau", "nvidia"):
                entries = temps.get(key)
                if entries:
                    vals = [e.current for e in entries if e.current and 0 < e.current < 130]
                    if vals:
                        gpu_t = int(round(max(vals)))
                        break
        except Exception:
            pass
    elif IS_WINDOWS:
        no_win = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        if shutil.which("nvidia-smi"):
            try:
                res = subprocess.run(
                    ["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                    capture_output=True, text=True, timeout=1.0, creationflags=no_win
                )
                if res.returncode == 0 and res.stdout.strip():
                    val = float(res.stdout.strip().splitlines()[0].strip())
                    if 0 < val < 130:
                        gpu_t = int(round(val))
            except Exception:
                pass
        try:
            res = subprocess.run(
                [
                    "powershell", "-NoProfile", "-Command",
                    "(Get-CimInstance -Namespace root/wmi -ClassName MSAcpi_ThermalZoneTemperature -ErrorAction SilentlyContinue | Select-Object -First 1).CurrentTemperature"
                ],
                capture_output=True, text=True, timeout=1.5, creationflags=no_win
            )
            if res.returncode == 0 and res.stdout.strip():
                raw_k = float(res.stdout.strip().splitlines()[0].strip())
                c_val = (raw_k / 10.0) - 273.15
                if 0 < c_val < 130:
                    cpu_t = int(round(c_val))
        except Exception:
            pass

    _temp_cache = (cpu_t, gpu_t)
    _last_temp_time = now
    return _temp_cache

_last_net_io = None
_last_net_time = 0.0

def _fmt_net_speed(bps):
    if bps >= 1048576:
        return f"{bps / 1048576.0:.1f}M"
    elif bps >= 1024:
        return f"{bps / 1024.0:.0f}K"
    return "0K"

def get_network_speed_text():
    """Возвращает текущую скорость скачивания и отдачи (↓ / ↑)."""
    global _last_net_io, _last_net_time
    try:
        now = time.time()
        cur = psutil.net_io_counters()
        if not cur:
            return "↓ 0K  ↑ 0K"
        if _last_net_io is None or now <= _last_net_time:
            _last_net_io = cur
            _last_net_time = now
            return "↓ 0K  ↑ 0K"
        dt = max(0.2, now - _last_net_time)
        down_bps = max(0.0, (cur.bytes_recv - _last_net_io.bytes_recv) / dt)
        up_bps = max(0.0, (cur.bytes_sent - _last_net_io.bytes_sent) / dt)
        _last_net_io = cur
        _last_net_time = now
        return f"↓ {_fmt_net_speed(down_bps)}  ↑ {_fmt_net_speed(up_bps)}"
    except Exception:
        return "↓ 0K  ↑ 0K"

def collect_system_metrics():
    """Сбор всех метрик в фоновом потоке без блокировки интерфейса (кроссплатформенно)."""
    cpu_usage = round(psutil.cpu_percent(), 1)
    ram_usage = round(psutil.virtual_memory().percent, 1)
    disk_path = ('/home' if os.path.exists('/home') else '/') if IS_LINUX else 'C:\\'
    disk_usage = round(psutil.disk_usage(disk_path).percent, 1)

    uptime_sec = int(time.time() - psutil.boot_time())
    hours = uptime_sec // 3600
    minutes = (uptime_sec % 3600) // 60
    uptime_str = f"{hours}ч {minutes}м"

    spotify_now = get_spotify_track()

    bat_pct = -1
    bat_plugged = True
    bat_secs = -1
    try:
        bat = psutil.sensors_battery()
        if bat is not None:
            bat_pct = round(bat.percent, 1)
            bat_plugged = bool(bat.power_plugged)
            if bat.secsleft is not None and bat.secsleft > 0 and bat.secsleft != psutil.POWER_TIME_UNLIMITED:
                bat_secs = int(bat.secsleft)
    except Exception:
        pass

    cpu_t, gpu_t = get_system_temperatures()
    net_text = get_network_speed_text()

    return {
        "action": "telemetry",
        "cpu": cpu_usage,
        "ram": ram_usage,
        "disk": disk_usage,
        "uptime": uptime_str,
        "battery": bat_pct,
        "battery_plugged": bat_plugged,
        "battery_secs": bat_secs,
        "temp_cpu": cpu_t,
        "temp_gpu": gpu_t,
        "net_text": net_text,
        "spotify": spotify_now
    }

# --- ПЕРЕХВАТ УВЕДОМЛЕНИЙ LINUX (D-BUS) ---
async def linux_notification_listener_loop():
    """
    Перехват уведомлений на Linux через dbus-monitor (org.freedesktop.Notifications).
    Безопасный: не читает текст сообщений, определяет только факт от Telegram, Discord, Steam.
    Не падает, если dbus-monitor отсутствует.
    """
    if not shutil.which("dbus-monitor"):
        return

    try:
        proc = await asyncio.create_subprocess_exec(
            "dbus-monitor",
            "interface='org.freedesktop.Notifications',member='Notify'",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL
        )
    except Exception as e:
        print(f"⚠️ Не удалось запустить dbus-monitor: {e}")
        return

    last_trigger = {"telegram": 0.0, "discord": 0.0, "steam": 0.0}

    try:
        while True:
            line_bytes = await proc.stdout.readline()
            if not line_bytes:
                break
            line = line_bytes.decode("utf-8", errors="ignore").lower()

            now = time.time()
            detected_app = None
            if "telegram" in line and APP_CONFIG.get("notify_telegram"):
                detected_app = "telegram"
            elif "discord" in line and APP_CONFIG.get("notify_discord"):
                detected_app = "discord"
            elif "steam" in line and APP_CONFIG.get("notify_steam"):
                detected_app = "steam"

            if detected_app and (now - last_trigger[detected_app] > 5.0):
                last_trigger[detected_app] = now
                msg = json.dumps({"action": "notify", "app": detected_app})
                if authenticated_phones:
                    await asyncio.gather(
                        *(phone.send(msg) for phone in list(authenticated_phones)),
                        return_exceptions=True
                    )
    except Exception:
        pass
    finally:
        try:
            proc.terminate()
        except Exception:
            pass

# --- ОТСЛЕЖИВАНИЕ УВЕДОМЛЕНИЙ WINDOWS ---
async def notification_listener_loop():
    if not WINRT_AVAILABLE:
        return

    try:
        listener = UserNotificationListener.current
        access = await listener.request_access_async()
        if access != UserNotificationListenerAccessStatus.ALLOWED:
            print("⚠️ Доступ к уведомлениям Windows не разрешен в параметрах системы.")
            return
    except Exception as e:
        print(f"⚠️ Не удалось запустить слушатель уведомлений: {e}")
        return

    seen_ids = set()
    try:
        initial = await listener.get_notifications_async(NotificationKinds.TOAST)
        for n in initial:
            seen_ids.add(n.id)
    except Exception:
        pass

    print("🔔 Слушатель знамений (Telegram / Discord / Steam) активен.")

    while True:
        try:
            if authenticated_phones and (
                APP_CONFIG.get("notify_telegram") or
                APP_CONFIG.get("notify_discord") or
                APP_CONFIG.get("notify_steam")
            ):
                notifications = await listener.get_notifications_async(NotificationKinds.TOAST)
                current_ids = set()

                for n in notifications:
                    current_ids.add(n.id)
                    if n.id not in seen_ids:
                        seen_ids.add(n.id)
                        app_name = ""
                        try:
                            app_name = n.app_info.display_info.display_name.lower()
                        except Exception:
                            pass

                        detected_app = None
                        if "telegram" in app_name and APP_CONFIG.get("notify_telegram"):
                            detected_app = "telegram"
                        elif "discord" in app_name and APP_CONFIG.get("notify_discord"):
                            detected_app = "discord"
                        elif "steam" in app_name and APP_CONFIG.get("notify_steam"):
                            detected_app = "steam"

                        if detected_app:
                            msg = json.dumps({"action": "notify", "app": detected_app})
                            await asyncio.gather(
                                *(phone.send(msg) for phone in list(authenticated_phones)),
                                return_exceptions=True
                            )

                seen_ids.intersection_update(current_ids)
        except Exception:
            pass

        await asyncio.sleep(1.5)

# --- АСИНХРОННАЯ ТЕЛЕМЕТРИЯ С ДЕЛЬТА-ОТПРАВКОЙ ---
async def telemetry_loop():
    last_sent_json = None
    last_force_send = 0.0

    while True:
        if authenticated_phones:
            metrics = await asyncio.to_thread(collect_system_metrics)
            payload = json.dumps(metrics, ensure_ascii=False)
            now = time.time()

            # Отправляем только если данные изменились или прошло 10 сек (heartbeat)
            if payload != last_sent_json or (now - last_force_send >= 10.0):
                last_sent_json = payload
                last_force_send = now
                await asyncio.gather(
                    *(phone.send(payload) for phone in list(authenticated_phones)),
                    return_exceptions=True
                )
        else:
            last_sent_json = None

        await asyncio.sleep(2.0)

# --- WEBSOCKET СЕРВЕР ---
async def ws_handler(websocket):
    try:
        async for message in websocket:
            data = json.loads(message)
            action = data.get("action")

            if action == "auth":
                if str(data.get("pin")) == str(APP_CONFIG["pin"]):
                    authenticated_phones.add(websocket)
                    print("📱 Последователь подключился!")
                    current_theme = APP_CONFIG.get("theme", "cult")
                    current_lang = APP_CONFIG.get("language", "ru")
                    lang_dict = ALL_LANGUAGES.get(current_lang, ALL_LANGUAGES.get("ru", {}))
                    auth_ok_msg = json.dumps({
                        "action": "auth_ok",
                        "theme": current_theme,
                        "font": APP_CONFIG.get("font", "auto"),
                        "lang": current_lang,
                        "dimmer": APP_CONFIG.get("dimmer", 100),
                        "oled_shift": bool(APP_CONFIG.get("oled_shift", False)),
                        "oled_black": bool(APP_CONFIG.get("oled_black", False)),
                        "translations": lang_dict.get("web", {}),
                        "theme_titles": lang_dict.get("theme_titles", {}).get(current_theme, {})
                    }, ensure_ascii=False)
                    await websocket.send(auth_ok_msg)
                    if current_layout_json:
                        await websocket.send(current_layout_json)
                    # Сразу отправляем свежую телеметрию новому клиенту
                    metrics = await asyncio.to_thread(collect_system_metrics)
                    await websocket.send(json.dumps(metrics, ensure_ascii=False))
                else:
                    await websocket.send(json.dumps({"action": "auth_fail"}))
                    await websocket.close()
                    return

            elif action == "launch" and websocket in authenticated_phones:
                app_id = data.get("id")
                app_path = registered_apps.get(app_id)
                if app_path:
                    launch_application(app_path)

            elif action == "media" and websocket in authenticated_phones:
                cmd = data.get("cmd")
                press_media_key(cmd)

    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        if websocket in authenticated_phones:
            authenticated_phones.remove(websocket)

async def run_server():
    print(f"🚀 WebSocket сервер запущен на порту 8765. PIN-код: {APP_CONFIG['pin']}")
    asyncio.create_task(telemetry_loop())
    if IS_WINDOWS:
        asyncio.create_task(notification_listener_loop())
    elif IS_LINUX:
        asyncio.create_task(linux_notification_listener_loop())
    async with websockets.serve(ws_handler, "0.0.0.0", 8765, reuse_address=True):
        await asyncio.Future()

def start_ws_server():
    global ws_loop
    ws_loop = asyncio.new_event_loop()
    asyncio.set_event_loop(ws_loop)
    ws_loop.run_until_complete(run_server())

async def broadcast_message(message):
    if authenticated_phones:
        await asyncio.gather(*(phone.send(message) for phone in list(authenticated_phones)), return_exceptions=True)

# --- МНОГОПОТОЧНЫЙ HTTP СЕРВЕР БЕЗ КЭША ---
class NoCacheHTTPRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def translate_path(self, path):
        target = super().translate_path(path)
        if os.path.exists(target):
            return target
        try:
            rel = os.path.relpath(target, BASE_DIR)
            bundled = os.path.join(RESOURCE_DIR, rel)
            if os.path.exists(bundled):
                return bundled
        except Exception:
            pass
        return target

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, format, *args):
        pass

def start_http_server():
    try:
        ThreadingHTTPServer.allow_reuse_address = True
        server_address = ('0.0.0.0', 8888)
        httpd = ThreadingHTTPServer(server_address, NoCacheHTTPRequestHandler)
        print("🌍 Веб-интерфейс доступен на порту 8888")
        httpd.serve_forever()
    except Exception as e:
        print(f"Ошибка веб-сервера: {e}")

# --- КАРТОЧКА ВИДЖЕТА С КЭШЕМ GIF И БЫСТРЫМ ВЫРАВНИВАНИЕМ ---
class CultWidgetCard(QGraphicsRectItem):
    SNAP_DIST = 8

    def __init__(self, w_type, title, value_text, accent_color, width=185, height=90,
                 app_id=None, app_path=None, media_file=None, page=0,
                 custom_title=None, custom_color=None, custom_bg=None,
                 show_seconds=True, show_date=False):
        super().__init__(0, 0, width, height)
        self.w_type = w_type
        self.page = int(page) if page is not None else 0
        self.card_title = title
        self.label_text = value_text
        self.accent_color = accent_color
        self.card_w = width
        self.card_h = height
        self.app_id = app_id
        self.app_path = app_path
        self.media_file = media_file
        self.custom_title = custom_title or None
        self.custom_color = custom_color or None
        self.custom_bg = custom_bg or None
        self.show_seconds = bool(show_seconds) if show_seconds is not None else True
        self.show_date = bool(show_date)
        self.is_resizing = False
        self._pre_drag_state = None
        self.movie = None
        self.static_pixmap = None

        # Кэши для исключения лишних вычислений при отрисовке
        self._gif_frame_cache = {}
        self._cached_cache_size = (0, 0)
        self._drag_snap_x = None
        self._drag_snap_y = None
        self._drag_bounds = (640, 360)

        current_theme_id = APP_CONFIG.get("theme", "cult")
        theme_cfg = THEMES.get(current_theme_id, THEMES["cult"])
        accents = theme_cfg.get("accents", {})
        if self.custom_color:
            self.accent_color = self.custom_color
        elif w_type in accents:
            accent_color = accents[w_type]
            self.accent_color = accent_color

        if w_type == "notify_anchor":
            side = min(width, height)
            self.card_w = side
            self.card_h = side
            self.setBrush(QBrush(QColor(230, 184, 0, 35)))
            self.setPen(QPen(QColor("#e6b800"), 2, Qt.PenStyle.DashLine))
            self.setZValue(100)
        else:
            bg_color = theme_cfg["card_bg"]
            border_color = self.accent_color
            if current_theme_id == "cult":
                if w_type == "spotify": bg_color = "#152119"
                elif w_type == "launcher": bg_color = "#2b1419"
            elif current_theme_id == "stardew":
                border_color = "#8c5826"
                if w_type == "launcher": bg_color = "#e6d3a5"; border_color = "#b87333"
                elif w_type == "spotify": bg_color = "#e8dbb7"; border_color = "#2e7d32"
            elif current_theme_id == "twilight":
                if w_type == "launcher": bg_color = "#2a2538"
                elif w_type in ("clock", "image"): border_color = "#3b354d"
            elif current_theme_id == "crimson":
                border_color = "#38383d"
                if w_type == "launcher":
                    bg_color = "#321d1a"
                    border_color = "#ef442c"
            elif current_theme_id == "minecraft":
                border_color = "#555555"
                if w_type == "launcher":
                    bg_color = "#3c8527"
                    border_color = "#6cc349"
            elif current_theme_id == "eclipse":
                border_color = "#262938"
                if w_type == "launcher":
                    bg_color = "#221814"
                    border_color = "#ea7b35"
            if self.custom_bg:
                bg_color = self.custom_bg
            if self.custom_color:
                border_color = self.custom_color
            self.setBrush(QBrush(QColor(bg_color)))
            self.setPen(QPen(QColor(border_color), 2 if current_theme_id not in ("crimson", "eclipse") else 1.5))
            self.setZValue(1)
        
        self.setFlag(self.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(self.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(self.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.setFlag(self.GraphicsItemFlag.ItemClipsChildrenToShape, True)
        
        text_color = theme_cfg["card_text"]
        is_minimal_theme = current_theme_id in ("twilight", "crimson", "eclipse")
        effective_title = self.custom_title if self.custom_title else title
        title_display = effective_title if (is_minimal_theme or self.custom_title) else f"✦ {effective_title}"

        if w_type == "image" and media_file:
            self.pixmap_item = QGraphicsPixmapItem(self)
            self.pixmap_item.setPos(4, 4)
            full_media_path = os.path.join(MEDIA_DIR, media_file)
            if os.path.exists(full_media_path):
                if media_file.lower().endswith(".gif"):
                    self.movie = QMovie(full_media_path)
                    self.movie.setCacheMode(QMovie.CacheMode.CacheAll)
                    self.movie.frameChanged.connect(self.update_gif_frame)
                    self.movie.start()
                else:
                    self.static_pixmap = QPixmap(full_media_path)
        elif w_type == "notify_anchor":
            self.circle_preview = QGraphicsEllipseItem(self)
            self.circle_preview.setPen(QPen(QColor("#e6b800"), 1, Qt.PenStyle.DotLine))
            self.circle_preview.setBrush(QBrush(QColor(230, 184, 0, 25)))
            self.title_item = QGraphicsTextItem("🔔", self)
            self.title_item.setDefaultTextColor(QColor("#e6b800"))
        elif w_type in ("spotify", "volume"):
            self.title_item = QGraphicsTextItem(title_display, self)
            self.title_item.setDefaultTextColor(QColor(self.accent_color))
            if w_type == "spotify":
                self.track_item = QGraphicsTextItem("♪ Исполнитель - Трек", self)
                self.track_item.setDefaultTextColor(QColor(text_color))
            
            if is_minimal_theme or IS_LINUX:
                btn_labels = ["◄◄", "►❚❚", "►►"] if w_type == "spotify" else ["−", "MUTE", "+"]
            else:
                btn_labels = ["⏮", "⏯", "⏭"] if w_type == "spotify" else ["🔉-", "🔇", "🔊+"]
            self.mini_boxes = []
            self.mini_texts = []
            box_bg = "#d8c49d" if current_theme_id == "stardew" else ("#1b1826" if current_theme_id == "twilight" else ("#1c1c1f" if current_theme_id == "crimson" else "#241d24"))
            box_border = "#8c5826" if current_theme_id == "stardew" else ("#3b354d" if current_theme_id == "twilight" else ("#3a3a40" if current_theme_id == "crimson" else self.accent_color))
            box_txt = "#3e2410" if current_theme_id == "stardew" else ("#e6e4f0" if current_theme_id == "twilight" else ("#f5f5f5" if current_theme_id == "crimson" else "#f2ebd9"))
            for lbl in btn_labels:
                box = QGraphicsRectItem(self)
                box.setBrush(QBrush(QColor(box_bg)))
                box.setPen(QPen(QColor(box_border), 1))
                txt = QGraphicsTextItem(lbl, box)
                txt.setDefaultTextColor(QColor(box_txt))
                self.mini_boxes.append(box)
                self.mini_texts.append(txt)
        elif w_type == "clock":
            self.title_item = QGraphicsTextItem(self.custom_title or "", self)
            self.title_item.setDefaultTextColor(QColor(self.accent_color))
            self.title_item.setVisible(bool(self.custom_title))
            clk_txt = "12:00:00" if self.show_seconds else "12:00"
            self.val_item = QGraphicsTextItem(clk_txt, self)
            self.val_item.setDefaultTextColor(QColor(text_color))
            self.date_item = QGraphicsTextItem("27.12", self)
            self.date_item.setDefaultTextColor(QColor(self.accent_color))
            self.date_item.setVisible(self.show_date)
        else:
            self.title_item = QGraphicsTextItem(title_display, self)
            self.title_item.setDefaultTextColor(QColor(self.accent_color))
            
            self.val_item = QGraphicsTextItem(value_text, self)
            self.val_item.setDefaultTextColor(QColor(text_color))
            
            if w_type in ("cpu", "ram", "disk", "battery", "temp"):
                self.bar_bg = QGraphicsRectItem(self)
                bar_bg_color = "#d8c49d" if current_theme_id == "stardew" else ("#171520" if current_theme_id == "twilight" else ("#18181a" if current_theme_id == "crimson" else "#2e262e"))
                self.bar_bg.setBrush(QBrush(QColor(bar_bg_color)))
                self.bar_bg.setPen(QPen(Qt.PenStyle.NoPen))
                
                self.bar_fill = QGraphicsRectItem(self)
                bar_fill_color = "#f5f5f5" if (current_theme_id == "crimson" and w_type == "battery") else self.accent_color
                self.bar_fill.setBrush(QBrush(QColor(bar_fill_color)))
                self.bar_fill.setPen(QPen(Qt.PenStyle.NoPen))

        self.grip_item = QGraphicsTextItem("◢", self)
        self.grip_item.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.grip_item.setDefaultTextColor(QColor("#ef442c" if current_theme_id == "crimson" else ("#9b72f3" if current_theme_id == "twilight" else "#e6b800")))

        self.update_inner_layout()

    def update_theme_style(self, theme_name, lang_name=None):
        if self.w_type == "notify_anchor":
            return
        theme_cfg = THEMES.get(theme_name, THEMES["cult"])
        accents = theme_cfg.get("accents", {})
        if self.custom_color:
            self.accent_color = self.custom_color
        elif self.w_type in accents:
            self.accent_color = accents[self.w_type]

        bg_color = theme_cfg["card_bg"]
        border_color = self.accent_color
        if theme_name == "cult":
            if self.w_type == "spotify": bg_color = "#152119"
            elif self.w_type == "launcher": bg_color = "#2b1419"
        elif theme_name == "stardew":
            border_color = "#8c5826"
            if self.w_type == "launcher": bg_color = "#e6d3a5"; border_color = "#b87333"
            elif self.w_type == "spotify": bg_color = "#e8dbb7"; border_color = "#2e7d32"
        elif theme_name == "twilight":
            if self.w_type == "launcher": bg_color = "#2a2538"
            elif self.w_type in ("clock", "image"): border_color = "#3b354d"
        elif theme_name == "crimson":
            border_color = "#38383d"
            if self.w_type == "launcher":
                bg_color = "#321d1a"
                border_color = "#ef442c"
        elif theme_name == "minecraft":
            border_color = "#555555"
            if self.w_type == "launcher":
                bg_color = "#3c8527"
                border_color = "#6cc349"
        elif theme_name == "eclipse":
            border_color = "#262938"
            if self.w_type == "launcher":
                bg_color = "#221814"
                border_color = "#ea7b35"

        if self.custom_bg:
            bg_color = self.custom_bg
        if self.custom_color:
            border_color = self.custom_color

        self.setBrush(QBrush(QColor(bg_color)))
        self.setPen(QPen(QColor(border_color), 2 if theme_name not in ("crimson", "eclipse") else 1.5))

        is_minimal_theme = theme_name in ("twilight", "crimson", "eclipse")
        new_title = get_theme_title(self.w_type, theme_name, lang_name)
        if hasattr(self, 'title_item') and self.title_item:
            if self.w_type == "clock":
                self.title_item.setPlainText(self.custom_title or "")
                self.title_item.setVisible(bool(self.custom_title))
            else:
                eff_title = self.custom_title if self.custom_title else new_title
                self.title_item.setPlainText(eff_title if (is_minimal_theme or self.custom_title) else f"✦ {eff_title}")
            self.title_item.setDefaultTextColor(QColor(self.accent_color))
        if hasattr(self, 'date_item') and self.date_item:
            self.date_item.setDefaultTextColor(QColor(self.accent_color))
            self.date_item.setVisible(self.show_date)
        if self.w_type == "clock" and hasattr(self, 'val_item') and self.val_item:
            self.val_item.setPlainText("12:00:00" if self.show_seconds else "12:00")
        elif self.w_type == "launcher" and hasattr(self, 'val_item') and self.val_item:
            self.val_item.setPlainText(self.label_text)

        text_color = theme_cfg["card_text"]
        if hasattr(self, 'val_item') and self.val_item:
            self.val_item.setDefaultTextColor(QColor(text_color))
        if hasattr(self, 'track_item') and self.track_item:
            self.track_item.setDefaultTextColor(QColor(text_color))
        if hasattr(self, 'bar_fill') and self.bar_fill:
            bar_fill_color = "#f5f5f5" if (theme_name == "crimson" and self.w_type == "battery") else self.accent_color
            self.bar_fill.setBrush(QBrush(QColor(bar_fill_color)))
        if hasattr(self, 'bar_bg') and self.bar_bg:
            bar_bg_color = "#d8c49d" if theme_name == "stardew" else ("#171520" if theme_name == "twilight" else ("#18181a" if theme_name == "crimson" else "#2e262e"))
            self.bar_bg.setBrush(QBrush(QColor(bar_bg_color)))
        if hasattr(self, 'mini_boxes'):
            box_bg = "#d8c49d" if theme_name == "stardew" else ("#1b1826" if theme_name == "twilight" else ("#1c1c1f" if theme_name == "crimson" else "#241d24"))
            box_border = "#8c5826" if theme_name == "stardew" else ("#3b354d" if theme_name == "twilight" else ("#3a3a40" if theme_name == "crimson" else self.accent_color))
            for box in self.mini_boxes:
                box.setPen(QPen(QColor(box_border), 1))
                box.setBrush(QBrush(QColor(box_bg)))
        if hasattr(self, 'mini_texts'):
            if is_minimal_theme or IS_LINUX:
                btn_labels = ["◄◄", "►❚❚", "►►"] if self.w_type == "spotify" else ["−", "MUTE", "+"]
            else:
                btn_labels = ["⏮", "⏯", "⏭"] if self.w_type == "spotify" else ["🔉-", "🔇", "🔊+"]
            box_txt = "#3e2410" if theme_name == "stardew" else ("#e6e4f0" if theme_name == "twilight" else ("#f5f5f5" if theme_name == "crimson" else "#f2ebd9"))
            for idx, txt in enumerate(self.mini_texts):
                if idx < len(btn_labels):
                    txt.setPlainText(btn_labels[idx])
                txt.setDefaultTextColor(QColor(box_txt))
        if hasattr(self, 'grip_item') and self.grip_item:
            self.grip_item.setDefaultTextColor(QColor("#ef442c" if theme_name == "crimson" else ("#9b72f3" if theme_name == "twilight" else "#e6b800")))
        self.update_inner_layout()

    def get_scene_bounds(self):
        if self.scene():
            r = self.scene().sceneRect()
            return int(r.width()), int(r.height())
        return APP_CONFIG["screen_w"], APP_CONFIG["screen_h"]

    def get_other_cards(self):
        if not self.scene():
            return []
        return [
            item for item in self.scene().items()
            if isinstance(item, CultWidgetCard) and item is not self and item.isVisible()
        ]

    def _prepare_snap_cache(self):
        """Предрасчет координат притяжения один раз при захвате карточки."""
        scene_w, scene_h = self.get_scene_bounds()
        self._drag_bounds = (scene_w, scene_h)
        max_x = float(max(0, scene_w - self.card_w))
        max_y = float(max(0, scene_h - self.card_h))

        x_targets = [(0.0, 0.0), (max_x, float(scene_w))]
        y_targets = [(0.0, 0.0), (max_y, float(scene_h))]

        for other in self.get_other_cards():
            ox = float(other.x())
            oy = float(other.y())
            ow = float(other.card_w)
            oh = float(other.card_h)

            x_targets.extend([
                (ox, ox),
                (ox + ow, ox + ow),
                (ox - self.card_w, ox),
                (ox + ow - self.card_w, ox + ow)
            ])
            y_targets.extend([
                (oy, oy),
                (oy + oh, oy + oh),
                (oy - self.card_h, oy),
                (oy + oh - self.card_h, oy + oh)
            ])

        self._drag_snap_x = x_targets
        self._drag_snap_y = y_targets

    def update_gif_frame(self):
        if not (self.movie and hasattr(self, "pixmap_item")):
            return
        target_size = (max(10, self.card_w - 8), max(10, self.card_h - 8))
        if self._cached_cache_size != target_size:
            self._gif_frame_cache.clear()
            self._cached_cache_size = target_size

        frame_num = self.movie.currentFrameNumber()
        scaled = self._gif_frame_cache.get(frame_num)
        if scaled is None:
            pix = self.movie.currentPixmap()
            if pix.isNull():
                return
            scaled = pix.scaled(
                target_size[0], target_size[1],
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self._gif_frame_cache[frame_num] = scaled

        self.pixmap_item.setPixmap(scaled)
        ox = (self.card_w - scaled.width()) / 2
        oy = (self.card_h - scaled.height()) / 2
        self.pixmap_item.setPos(ox, oy)

    def _fit_text_item(self, item, base_pt, max_w, bold=True, min_pt=6):
        pt = max(min_pt, int(base_pt))
        item.setFont(get_widget_qfont(pt, bold=bold))
        if max_w <= 12:
            return
        w = item.boundingRect().width()
        if w > max_w and w > 0:
            pt = max(min_pt, int(pt * (max_w / w) * 0.96))
            item.setFont(get_widget_qfont(pt, bold=bold))
            while pt > min_pt and item.boundingRect().width() > max_w:
                pt -= 1
                item.setFont(get_widget_qfont(pt, bold=bold))

    def update_inner_layout(self):
        self.setRect(0, 0, self.card_w, self.card_h)
        max_text_w = max(20, self.card_w - 16)

        if self.w_type == "image":
            if self.movie:
                self.update_gif_frame()
            elif self.static_pixmap and not self.static_pixmap.isNull():
                scaled = self.static_pixmap.scaled(
                    max(10, self.card_w - 8), max(10, self.card_h - 8),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.pixmap_item.setPixmap(scaled)
                ox = (self.card_w - scaled.width()) / 2
                oy = (self.card_h - scaled.height()) / 2
                self.pixmap_item.setPos(ox, oy)
        elif self.w_type == "notify_anchor":
            self.circle_preview.setRect(4, 4, self.card_w - 8, self.card_h - 8)
            pt = max(12, min(200, int(self.card_h * 0.28)))
            self.title_item.setFont(QFont("Georgia", pt))
            br = self.title_item.boundingRect()
            self.title_item.setPos((self.card_w - br.width()) / 2, (self.card_h - br.height()) / 2)
        elif self.w_type in ("spotify", "volume"):
            title_pt = max(8, min(120, int(self.card_h * 0.11)))
            self._fit_text_item(self.title_item, title_pt, max_text_w, bold=True, min_pt=6)
            self.title_item.setPos(8, 4)

            if self.w_type == "spotify":
                tr_pt = max(8, min(120, int(self.card_h * 0.12)))
                self._fit_text_item(self.track_item, tr_pt, max_text_w, bold=False, min_pt=6)
                self.track_item.setPos(8, int(self.card_h * 0.25))
                btn_y = int(self.card_h * 0.52)
            else:
                btn_y = int(self.card_h * 0.36)

            btn_h = max(20, self.card_h - btn_y - 10)
            total_inner_w = max(60, self.card_w - 16)
            gap = 5
            btn_w = max(18, (total_inner_w - gap * 2) / 3.0)
            btn_pt = max(8, min(150, int(btn_h * 0.38)))

            mini_font_family = "DejaVu Sans" if IS_LINUX else "Segoe UI Emoji"
            for i, (box, txt) in enumerate(zip(self.mini_boxes, self.mini_texts)):
                bx = 8 + i * (btn_w + gap)
                box.setRect(bx, btn_y, btn_w, btn_h)
                cur_pt = btn_pt
                txt.setFont(QFont(mini_font_family, cur_pt, QFont.Weight.Bold))
                while cur_pt > 6 and txt.boundingRect().width() > (btn_w - 6):
                    cur_pt -= 1
                    txt.setFont(QFont(mini_font_family, cur_pt, QFont.Weight.Bold))
                tbr = txt.boundingRect()
                txt.setPos(bx + (btn_w - tbr.width()) / 2, btn_y + (btn_h - tbr.height()) / 2)
        elif self.w_type == "clock":
            has_hdr = bool(self.custom_title)
            has_dt = bool(self.show_date)
            self.val_item.setPlainText("12:00:00" if self.show_seconds else "12:00")

            hdr_h = 0
            if hasattr(self, 'title_item') and self.title_item:
                self.title_item.setVisible(has_hdr)
                if has_hdr:
                    hdr_pt = max(8, min(110, int(self.card_h * 0.14)))
                    self._fit_text_item(self.title_item, hdr_pt, max_text_w, bold=True, min_pt=6)
                    hbr = self.title_item.boundingRect()
                    hdr_h = hbr.height()

            h_mult = 0.42 if (has_hdr or has_dt) else 0.56
            w_mult = 0.26 if not self.show_seconds else 0.17
            val_pt = max(16, min(360, min(int(self.card_h * h_mult), int(self.card_w * w_mult))))
            self._fit_text_item(self.val_item, val_pt, max_text_w, bold=True, min_pt=8)
            vbr = self.val_item.boundingRect()

            dt_h = 0
            if hasattr(self, 'date_item') and self.date_item:
                self.date_item.setVisible(has_dt)
                if has_dt:
                    dt_pt = max(10, min(120, int(self.card_h * 0.18)))
                    self._fit_text_item(self.date_item, dt_pt, max_text_w, bold=False, min_pt=7)
                    dbr = self.date_item.boundingRect()
                    dt_h = dbr.height()

            total_h = (hdr_h if has_hdr else 0) + vbr.height() + (dt_h if has_dt else 0)
            cur_y = max(2.0, (self.card_h - total_h) / 2.0)
            if has_hdr and hasattr(self, 'title_item') and self.title_item:
                hbr = self.title_item.boundingRect()
                self.title_item.setPos((self.card_w - hbr.width()) / 2.0, cur_y)
                cur_y += hbr.height() * 0.85
            self.val_item.setPos((self.card_w - vbr.width()) / 2.0, cur_y)
            cur_y += vbr.height() * 0.88
            if has_dt and hasattr(self, 'date_item') and self.date_item:
                dbr = self.date_item.boundingRect()
                self.date_item.setPos((self.card_w - dbr.width()) / 2.0, cur_y)
        else:
            title_pt = max(8, min(120, int(self.card_h * 0.11)))
            self._fit_text_item(self.title_item, title_pt, max_text_w, bold=True, min_pt=6)
            self.title_item.setPos(8, 5)

            if self.w_type == "launcher":
                val_pt = max(11, min(220, int(self.card_h * 0.22)))
            elif self.w_type == "network":
                val_pt = max(10, min(200, int(self.card_h * 0.20)))
            else:
                val_pt = max(14, min(280, int(self.card_h * 0.24)))

            self._fit_text_item(self.val_item, val_pt, max_text_w, bold=True, min_pt=7)
            self.val_item.setPos(8, int(self.card_h * 0.28))

            if self.w_type in ("cpu", "ram", "disk", "battery", "temp"):
                bar_h = max(6, int(self.card_h * 0.09))
                bar_y = self.card_h - bar_h - 10
                bar_w = max(20, self.card_w - 20)
                self.bar_bg.setRect(10, bar_y, bar_w, bar_h)
                self.bar_fill.setRect(10, bar_y, bar_w * 0.45, bar_h)

        self.grip_item.setPos(self.card_w - 18, self.card_h - 20)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.RightButton:
            event.accept()
            return
        self._pre_drag_state = (int(self.x()), int(self.y()), int(self.card_w), int(self.card_h))
        if self.scene() and hasattr(self.scene(), "editor_ref") and self.scene().editor_ref:
            self._pre_drag_snapshot = self.scene().editor_ref.build_layout_list()
        else:
            self._pre_drag_snapshot = None
        pos = event.pos()
        if pos.x() >= self.card_w - 20 and pos.y() >= self.card_h - 20:
            self.is_resizing = True
            event.accept()
            return
        self.is_resizing = False
        self._prepare_snap_cache()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.is_resizing:
            pos = event.pos()
            scene_w, scene_h = self.get_scene_bounds()
            max_w = scene_w - int(self.x())
            max_h = scene_h - int(self.y())

            if self.w_type == "notify_anchor":
                raw_side = max(int(pos.x()), int(pos.y()))
                side = max(45, min(raw_side, max_w, max_h))
                self.card_w = side
                self.card_h = side
            else:
                min_w = 50 if self.w_type == "image" else 110
                min_h = 50 if self.w_type == "image" else 55
                new_w = max(min_w, min(int(pos.x()), max_w))
                new_h = max(min_h, min(int(pos.y()), max_h))

                cur_x, cur_y = int(self.x()), int(self.y())
                for other in self.get_other_cards():
                    ox, oy = int(other.x()), int(other.y())
                    ow, oh = other.card_w, other.card_h
                    if abs((cur_x + new_w) - (ox + ow)) <= 6:
                        new_w = (ox + ow) - cur_x
                    elif abs((cur_x + new_w) - ox) <= 6:
                        new_w = ox - cur_x
                    if abs((cur_y + new_h) - (oy + oh)) <= 6:
                        new_h = (oy + oh) - cur_y
                    elif abs((cur_y + new_h) - oy) <= 6:
                        new_h = oy - cur_y

                self.card_w = max(min_w, min(new_w, max_w))
                self.card_h = max(min_h, min(new_h, max_h))

            self.update_inner_layout()
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_snap_x = None
        self._drag_snap_y = None
        was_resizing = self.is_resizing
        if self.is_resizing:
            self.is_resizing = False
            event.accept()
        else:
            if self.scene() and hasattr(self.scene(), "clear_guides"):
                self.scene().clear_guides()
            super().mouseReleaseEvent(event)

        cur_state = (int(self.x()), int(self.y()), int(self.card_w), int(self.card_h))
        if self._pre_drag_state and cur_state != self._pre_drag_state:
            if self.scene() and hasattr(self.scene(), "editor_ref") and self.scene().editor_ref:
                if getattr(self, "_pre_drag_snapshot", None) is not None:
                    self.scene().editor_ref.push_undo_snapshot(self._pre_drag_snapshot)
        self._pre_drag_state = None
        self._pre_drag_snapshot = None

    def contextMenuEvent(self, event):
        editor = self.scene().editor_ref if (self.scene() and hasattr(self.scene(), "editor_ref")) else None
        if not editor:
            return
        self.scene().clearSelection()
        self.setSelected(True)

        menu = QMenu()
        is_light = (APP_CONFIG.get("ui_mode", "dark") == "light")
        if is_light:
            menu.setStyleSheet("""
                QMenu { background-color: #ffffff; color: #0f172a; border: 1px solid #cbd5e1; border-radius: 7px; padding: 4px; font-family: "Segoe UI", sans-serif; font-size: 12px; }
                QMenu::item { padding: 6px 18px 6px 12px; border-radius: 5px; }
                QMenu::item:selected { background-color: #fff7ed; color: #b91c1c; }
                QMenu::separator { height: 1px; background-color: #e2e8f0; margin: 4px 6px; }
            """)
        else:
            menu.setStyleSheet("""
                QMenu { background-color: #161622; color: #edf0f7; border: 1px solid #2b2638; border-radius: 7px; padding: 4px; font-family: "Segoe UI", sans-serif; font-size: 12px; }
                QMenu::item { padding: 6px 18px 6px 12px; border-radius: 5px; }
                QMenu::item:selected { background-color: #2c1d22; color: #fbbf24; }
                QMenu::separator { height: 1px; background-color: #262133; margin: 4px 6px; }
            """)

        act_edit = None
        if self.w_type not in ("notify_anchor", "image"):
            act_edit = menu.addAction("⚙  Настроить виджет…" if APP_CONFIG.get("language", "ru") == "ru" else "⚙  Customize Widget…")
        act_dup = None
        if self.w_type != "notify_anchor":
            act_dup = menu.addAction("📋  Дублировать (Ctrl+D)" if APP_CONFIG.get("language", "ru") == "ru" else "📋  Duplicate (Ctrl+D)")
        menu.addSeparator()
        act_del = menu.addAction("🗑  Удалить (Del)" if APP_CONFIG.get("language", "ru") == "ru" else "🗑  Delete (Del)")

        chosen = menu.exec(event.screenPos())
        if chosen is None:
            return
        if chosen == act_edit:
            editor.customize_widget_card(self)
        elif chosen == act_dup:
            editor.duplicate_selected_widgets()
        elif chosen == act_del:
            editor.delete_selected_widgets()

    def itemChange(self, change, value):
        if change == self.GraphicsItemChange.ItemPositionChange:
            if self._drag_snap_x is None:
                self._prepare_snap_cache()

            scene_w, scene_h = self._drag_bounds
            max_x = float(max(0, scene_w - self.card_w))
            max_y = float(max(0, scene_h - self.card_h))

            new_x = max(0.0, min(value.x(), max_x))
            new_y = max(0.0, min(value.y(), max_y))

            snap_x_line = None
            snap_y_line = None

            best_dx = self.SNAP_DIST + 1
            for target_x, guide_x in self._drag_snap_x:
                if 0.0 <= target_x <= max_x:
                    dx = abs(new_x - target_x)
                    if dx < best_dx:
                        best_dx = dx
                        new_x = target_x
                        snap_x_line = guide_x

            best_dy = self.SNAP_DIST + 1
            for target_y, guide_y in self._drag_snap_y:
                if 0.0 <= target_y <= max_y:
                    dy = abs(new_y - target_y)
                    if dy < best_dy:
                        best_dy = dy
                        new_y = target_y
                        snap_y_line = guide_y

            if self.scene() and hasattr(self.scene(), "update_guides"):
                self.scene().update_guides(snap_x_line, snap_y_line)

            return QPointF(new_x, new_y)
        return super().itemChange(change, value)

# --- СЦЕНА С НАПРАВЛЯЮЩИМИ ЛИНИЯМИ ---
class AltarGraphicsScene(QGraphicsScene):
    def __init__(self, x, y, w, h):
        super().__init__(x, y, w, h)
        self.guide_v = None
        self.guide_h = None

    def update_guides(self, x_pos, y_pos):
        self.clear_guides()
        pen = QPen(QColor("#e6b800"), 1, Qt.PenStyle.DashLine)
        r = self.sceneRect()
        if x_pos is not None:
            self.guide_v = self.addLine(x_pos, 0, x_pos, r.height(), pen)
            self.guide_v.setZValue(500)
        if y_pos is not None:
            self.guide_h = self.addLine(0, y_pos, r.width(), y_pos, pen)
            self.guide_h.setZValue(500)

    def clear_guides(self):
        if self.guide_v:
            self.removeItem(self.guide_v)
            self.guide_v = None
        if self.guide_h:
            self.removeItem(self.guide_h)
            self.guide_h = None

def normalize_canvas_size(w, h):
    """Пропорционально сжимает сверхбольшие разрешения к удобной базе редактора, сохраняя соотношение сторон."""
    if max(w, h) <= 1050:
        return w, h
    long_side = max(w, h)
    short_side = min(w, h)
    ratio = long_side / float(max(1, short_side))
    target_short = 360 if ratio >= 1.65 else 600
    scale = target_short / float(short_side)
    if long_side * scale > 1024:
        scale = 1024.0 / float(long_side)
    nw = max(240, int(round(w * scale)))
    nh = max(240, int(round(h * scale)))
    return nw, nh

class AltarGraphicsView(QGraphicsView):
    """Холст редактора с автоматическим вписыванием любого разрешения и закруглёнными краями экрана."""
    def __init__(self, scene, parent=None):
        super().__init__(scene, parent)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    def fit_canvas(self):
        if not self.scene():
            return
        r = self.scene().sceneRect()
        if r.width() > 0 and r.height() > 0:
            self.fitInView(r.adjusted(-2, -2, 2, 2), Qt.AspectRatioMode.KeepAspectRatio)

    def drawForeground(self, painter, rect):
        super().drawForeground(painter, rect)
        if not self.scene():
            return
        r = self.scene().sceneRect()
        if r.width() <= 0 or r.height() <= 0:
            return
        is_light = (APP_CONFIG.get("ui_mode", "dark") == "light")
        bg_col = QColor("#d7dbe2" if is_light else "#0e1017")
        cur_t = APP_CONFIG.get("theme", "cult")
        theme_border = THEMES.get(cur_t, THEMES["cult"]).get("border", "#262938")
        frame_col = QColor("#b0b7c6" if is_light else theme_border)

        rad = max(4.0, min(r.width(), r.height()) * 0.016)
        screen_path = QPainterPath()
        screen_path.addRoundedRect(r, rad, rad)

        outer_rect = rect.united(r).adjusted(-40, -40, 40, 40)
        outer_path = QPainterPath()
        outer_path.addRect(outer_rect)
        mask_path = outer_path.subtracted(screen_path)

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(bg_col))
        painter.drawPath(mask_path)

        pen = QPen(frame_col, 1.5)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(screen_path)
        painter.restore()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fit_canvas()

    def showEvent(self, event):
        super().showEvent(event)
        self.fit_canvas()

# --- ОКНО "О ПРОЕКТЕ" ---
class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("about_title"))
        self.setFixedSize(460, 390)
        is_light = (APP_CONFIG.get("ui_mode", "dark") == "light")
        bg = "#e4e7ed" if is_light else "#151822"
        border = "#b8becb" if is_light else "#252b3d"
        text = "#181c24" if is_light else "#edf0f7"
        muted = "#474f5e" if is_light else "#b6c0d2"
        accent = "#c2410c" if is_light else "#f59e0b"
        btn_bg = "#dcdfe6" if is_light else "#1b1f2d"
        btn_hover = "#efe0d4" if is_light else "#24293b"

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {bg};
                color: {text};
                font-family: "Segoe UI", Roboto, "Noto Sans", sans-serif;
            }}
            QLabel {{
                color: {muted};
                font-size: 13px;
                background: transparent;
            }}
            QPushButton {{
                background-color: {btn_bg};
                color: {text};
                border: 1px solid {border};
                padding: 8px 18px;
                font-weight: 600;
                border-radius: 7px;
                font-size: 12px;
            }}
            QPushButton:hover {{
                background-color: {btn_hover};
                border-color: {accent};
                color: {accent};
            }}
            QPushButton#primaryBtn {{
                background-color: {accent};
                color: #ffffff;
                border: none;
            }}
            QPushButton#primaryBtn:hover {{
                background-color: #d97706;
                color: #ffffff;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(14)

        title = QLabel("♛  " + tr("about_heading"))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"color: {text}; font-size: 19px; font-weight: 700;")
        layout.addWidget(title)

        story = QLabel(tr("about_text"))
        story.setWordWrap(True)
        story.setTextFormat(Qt.TextFormat.RichText)
        story.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(story)

        layout.addStretch()

        btns_row = QHBoxLayout()
        btns_row.setSpacing(10)
        btn_guide = QPushButton("📖  " + tr("btn_guide"))
        btn_guide.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_guide.clicked.connect(self.open_guide)

        btn_gh = QPushButton("↗  " + tr("btn_github"))
        btn_gh.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_gh.clicked.connect(lambda: webbrowser.open(GITHUB_URL))

        btn_close = QPushButton(tr("about_close"))
        btn_close.setObjectName("primaryBtn")
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.clicked.connect(self.accept)

        btns_row.addStretch()
        btns_row.addWidget(btn_guide)
        btns_row.addWidget(btn_gh)
        btns_row.addWidget(btn_close)
        btns_row.addStretch()
        layout.addLayout(btns_row)
        apply_windows_titlebar_theme(self, is_dark=not is_light)

    def open_guide(self):
        parent_ed = self.parent()
        self.accept()
        if parent_ed and hasattr(parent_ed, "show_onboarding"):
            parent_ed.show_onboarding(force=True)

# --- МАСТЕР ПЕРВОГО ЗАПУСКА (ИНСТРУКЦИЯ) ---
class OnboardingDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("onb_window_title"))
        self.setFixedSize(700, 560)
        self.step_idx = 0
        self.steps = [
            ("onboarding/step1.png", "onb_s1_title", "onb_s1_desc"),
            ("onboarding/step2.png", "onb_s2_title", "onb_s2_desc"),
            ("onboarding/step3.png", "onb_s3_title", "onb_s3_desc"),
            ("onboarding/step4.png", "onb_s4_title", "onb_s4_desc"),
            ("onboarding/step5.png", "onb_s5_title", "onb_s5_desc"),
        ]

        is_light = (APP_CONFIG.get("ui_mode", "dark") == "light")
        bg = "#e4e7ed" if is_light else "#14141e"
        img_bg = "#d2d6df" if is_light else "#11111a"
        border = "#b8becb" if is_light else "#272336"
        text = "#181c24" if is_light else "#f8f1e5"
        muted = "#474f5e" if is_light else "#b6c0d2"
        accent = "#b91c1c" if is_light else "#eab308"
        btn_bg = "#dcdfe6" if is_light else "#1c1c29"
        btn_hover = "#efe0d4" if is_light else "#262538"

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {bg};
                color: {text};
                font-family: "Segoe UI", Roboto, "Noto Sans", sans-serif;
            }}
            QLabel {{ background: transparent; color: {text}; }}
            QLabel#stepImg {{
                background-color: {img_bg};
                border: 1px solid {border};
                border-radius: 10px;
            }}
            QPushButton {{
                background-color: {btn_bg};
                color: {text};
                border: 1px solid {border};
                border-radius: 7px;
                padding: 7px 16px;
                font-weight: 600;
                font-size: 12px;
            }}
            QPushButton:hover {{
                background-color: {btn_hover};
                border-color: {accent};
            }}
            QPushButton#skipBtn {{
                background-color: transparent;
                border: none;
                color: {muted};
                padding: 7px 10px;
            }}
            QPushButton#skipBtn:hover {{
                color: {text};
            }}
            QPushButton#primaryBtn {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #991b1b, stop:1 #dc2626);
                color: #ffffff;
                border: 1px solid #eab308;
                padding: 8px 18px;
                font-weight: 700;
            }}
            QPushButton#primaryBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #b91c1c, stop:1 #ef4444);
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(12)

        # Верхняя строка: шаг + индикатор точек
        top_row = QHBoxLayout()
        self.lbl_counter = QLabel()
        self.lbl_counter.setStyleSheet(f"color: {accent}; font-size: 12px; font-weight: 700; letter-spacing: 0.6px;")
        top_row.addWidget(self.lbl_counter)
        top_row.addStretch()

        self.dot_labels = []
        for _ in self.steps:
            d = QLabel("●")
            d.setStyleSheet(f"color: {border}; font-size: 11px;")
            top_row.addWidget(d)
            self.dot_labels.append(d)
        layout.addLayout(top_row)

        self.lbl_title = QLabel()
        self.lbl_title.setStyleSheet(f"color: {text}; font-size: 18px; font-weight: 700;")
        layout.addWidget(self.lbl_title)

        self.lbl_img = QLabel()
        self.lbl_img.setObjectName("stepImg")
        self.lbl_img.setFixedSize(652, 344)
        self.lbl_img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.lbl_img, alignment=Qt.AlignmentFlag.AlignCenter)

        self.lbl_desc = QLabel()
        self.lbl_desc.setWordWrap(True)
        self.lbl_desc.setTextFormat(Qt.TextFormat.RichText)
        self.lbl_desc.setStyleSheet(f"color: {muted}; font-size: 13px; line-height: 1.4;")
        self.lbl_desc.setMinimumHeight(58)
        layout.addWidget(self.lbl_desc)

        layout.addStretch()

        nav_row = QHBoxLayout()
        self.btn_skip = QPushButton(tr("onb_skip"))
        self.btn_skip.setObjectName("skipBtn")
        self.btn_skip.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_skip.clicked.connect(self.finish_onboarding)

        self.btn_prev = QPushButton(tr("onb_prev"))
        self.btn_prev.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_prev.clicked.connect(self.prev_step)

        self.btn_next = QPushButton(tr("onb_next"))
        self.btn_next.setObjectName("primaryBtn")
        self.btn_next.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_next.clicked.connect(self.next_step)

        nav_row.addWidget(self.btn_skip)
        nav_row.addStretch()
        nav_row.addWidget(self.btn_prev)
        nav_row.addSpacing(6)
        nav_row.addWidget(self.btn_next)
        layout.addLayout(nav_row)

        self._accent_col = accent
        self._muted_col = border
        self.render_step()
        apply_windows_titlebar_theme(self, is_dark=not is_light)

    def render_step(self):
        img_rel, title_key, desc_key = self.steps[self.step_idx]
        total = len(self.steps)
        self.lbl_counter.setText("✦  " + tr("onb_step_fmt", cur=self.step_idx + 1, total=total))
        self.lbl_title.setText(tr(title_key))
        self.lbl_desc.setText(tr(desc_key))

        for i, d in enumerate(self.dot_labels):
            d.setStyleSheet(f"color: {self._accent_col if i == self.step_idx else self._muted_col}; font-size: {'13px' if i == self.step_idx else '10px'};")

        img_path = get_resource_path(img_rel)
        if os.path.exists(img_path):
            pix = QPixmap(img_path)
            if not pix.isNull():
                self.lbl_img.setPixmap(pix.scaled(644, 336, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            else:
                self.lbl_img.setText("")
        else:
            self.lbl_img.setText("")

        self.btn_prev.setVisible(self.step_idx > 0)
        is_last = (self.step_idx == total - 1)
        self.btn_next.setText(tr("onb_done") if is_last else tr("onb_next"))

    def prev_step(self):
        if self.step_idx > 0:
            self.step_idx -= 1
            self.render_step()

    def next_step(self):
        if self.step_idx < len(self.steps) - 1:
            self.step_idx += 1
            self.render_step()
        else:
            self.finish_onboarding()

    def finish_onboarding(self):
        APP_CONFIG["onboarding_done"] = True
        save_config(APP_CONFIG)
        self.accept()

    def closeEvent(self, event):
        APP_CONFIG["onboarding_done"] = True
        save_config(APP_CONFIG)
        super().closeEvent(event)

# --- ДИАЛОГ НАСТРОЙКИ ВИДЖЕТА (ПКМ) ---
class WidgetSettingsDialog(QDialog):
    def __init__(self, parent, card):
        super().__init__(parent)
        self.card = card
        is_ru = (APP_CONFIG.get("language", "ru") == "ru")
        self.setWindowTitle("Настройка виджета" if is_ru else "Customize Widget")
        self.setFixedWidth(400)

        is_light = (APP_CONFIG.get("ui_mode", "dark") == "light")
        bg = "#e4e7ed" if is_light else "#151520"
        card_bg = "#dcdfe6" if is_light else "#1c1c29"
        border = "#b8becb" if is_light else "#2b2638"
        text = "#181c24" if is_light else "#edf0f7"
        muted = "#525969" if is_light else "#94a3b8"
        accent = "#b91c1c" if is_light else "#eab308"

        self.setStyleSheet(f"""
            QDialog {{ background-color: {bg}; color: {text}; font-family: "Segoe UI", Roboto, sans-serif; }}
            QLabel {{ color: {text}; background: transparent; font-size: 12px; }}
            QLineEdit {{
                background-color: {card_bg}; color: {text}; border: 1px solid {border};
                border-radius: 6px; padding: 6px 9px; font-size: 13px;
            }}
            QLineEdit:focus {{ border-color: {accent}; }}
            QCheckBox {{ color: {text}; background: transparent; font-size: 13px; spacing: 8px; }}
            QPushButton {{
                background-color: {card_bg}; color: {text}; border: 1px solid {border};
                border-radius: 6px; padding: 6px 12px; font-weight: 600; font-size: 12px;
            }}
            QPushButton:hover {{ border-color: {accent}; }}
            QPushButton#saveBtn {{
                background-color: #b91c1c; color: #ffffff; border: 1px solid #eab308;
            }}
            QPushButton#saveBtn:hover {{ background-color: #dc2626; }}
        """)

        self.chosen_color = card.custom_color
        self.chosen_bg = card.custom_bg

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        hdr = QLabel(("⚙  Настройка виджета" if is_ru else "⚙  Customize Widget") + f" ({card.w_type.upper()})")
        hdr.setStyleSheet(f"font-size: 15px; font-weight: 700; color: {text};")
        layout.addWidget(hdr)

        # Заголовок / Текст кнопки
        lbl_t = QLabel("Свой заголовок (пусто — по умолчанию):" if is_ru else "Custom title (empty = default):")
        lbl_t.setStyleSheet(f"color: {muted};")
        layout.addWidget(lbl_t)
        self.edit_title = QLineEdit(card.custom_title or "")
        self.edit_title.setPlaceholderText("По теме" if is_ru else "Theme default")
        layout.addWidget(self.edit_title)

        self.edit_label = None
        if card.w_type == "launcher":
            lbl_btn = QLabel("Текст на кнопке:" if is_ru else "Button label:")
            lbl_btn.setStyleSheet(f"color: {muted};")
            layout.addWidget(lbl_btn)
            self.edit_label = QLineEdit(card.label_text or "")
            layout.addWidget(self.edit_label)

        # Цвет акцента
        row_acc = QHBoxLayout()
        row_acc.addWidget(QLabel("Цвет акцента:" if is_ru else "Accent color:"))
        row_acc.addStretch()
        self.btn_pick_color = QPushButton("Выбрать…" if is_ru else "Pick…")
        self.btn_pick_color.clicked.connect(self.pick_accent_color)
        self.btn_reset_color = QPushButton("Сброс" if is_ru else "Reset")
        self.btn_reset_color.clicked.connect(self.reset_accent_color)
        row_acc.addWidget(self.btn_pick_color)
        row_acc.addWidget(self.btn_reset_color)
        layout.addLayout(row_acc)

        # Цвет фона карточки
        row_bg = QHBoxLayout()
        row_bg.addWidget(QLabel("Цвет фона карточки:" if is_ru else "Card background:"))
        row_bg.addStretch()
        self.btn_pick_bg = QPushButton("Выбрать…" if is_ru else "Pick…")
        self.btn_pick_bg.clicked.connect(self.pick_bg_color)
        self.btn_reset_bg = QPushButton("Сброс" if is_ru else "Reset")
        self.btn_reset_bg.clicked.connect(self.reset_bg_color)
        row_bg.addWidget(self.btn_pick_bg)
        row_bg.addWidget(self.btn_reset_bg)
        layout.addLayout(row_bg)

        self._refresh_color_buttons()

        # Спец. настройки для часов
        self.chk_seconds = None
        self.chk_date = None
        if card.w_type == "clock":
            self.chk_seconds = QCheckBox("Показывать секунды (12:00:00)" if is_ru else "Show seconds (12:00:00)")
            self.chk_seconds.setChecked(bool(card.show_seconds))
            layout.addWidget(self.chk_seconds)

            self.chk_date = QCheckBox("Показывать дату под часами" if is_ru else "Show date below clock")
            self.chk_date.setChecked(bool(card.show_date))
            layout.addWidget(self.chk_date)

        layout.addSpacing(6)
        btns = QHBoxLayout()
        btns.addStretch()
        btn_cancel = QPushButton("Отмена" if is_ru else "Cancel")
        btn_cancel.clicked.connect(self.reject)
        btn_ok = QPushButton("Сохранить" if is_ru else "Save")
        btn_ok.setObjectName("saveBtn")
        btn_ok.clicked.connect(self.accept)
        btns.addWidget(btn_cancel)
        btns.addWidget(btn_ok)
        layout.addLayout(btns)
        apply_windows_titlebar_theme(self, is_dark=not is_light)

    def _refresh_color_buttons(self):
        if self.chosen_color:
            self.btn_pick_color.setStyleSheet(f"background-color: {self.chosen_color}; color: #ffffff; border: 1px solid #888;")
            self.btn_pick_color.setText(self.chosen_color)
        else:
            self.btn_pick_color.setStyleSheet("")
            self.btn_pick_color.setText("По теме" if APP_CONFIG.get("language", "ru") == "ru" else "Default")

        if self.chosen_bg:
            self.btn_pick_bg.setStyleSheet(f"background-color: {self.chosen_bg}; color: #ffffff; border: 1px solid #888;")
            self.btn_pick_bg.setText(self.chosen_bg)
        else:
            self.btn_pick_bg.setStyleSheet("")
            self.btn_pick_bg.setText("По теме" if APP_CONFIG.get("language", "ru") == "ru" else "Default")

    def pick_accent_color(self):
        init_c = QColor(self.chosen_color or self.card.accent_color or "#eab308")
        c = QColorDialog.getColor(init_c, self)
        if c.isValid():
            self.chosen_color = c.name()
            self._refresh_color_buttons()

    def reset_accent_color(self):
        self.chosen_color = None
        self._refresh_color_buttons()

    def pick_bg_color(self):
        init_c = QColor(self.chosen_bg or "#151720")
        c = QColorDialog.getColor(init_c, self)
        if c.isValid():
            self.chosen_bg = c.name()
            self._refresh_color_buttons()

    def reset_bg_color(self):
        self.chosen_bg = None
        self._refresh_color_buttons()

# --- ГРАФИЧЕСКИЙ РЕДАКТОР ---
class DashboardEditor(QMainWindow):
    def __init__(self, app_manager=None):
        super().__init__()
        self.app_manager = app_manager
        self.current_ip = get_current_ip()
        
        cur_theme = APP_CONFIG.get("theme", "cult")
        cur_lang = APP_CONFIG.get("language", "ru")
        theme_names = ALL_LANGUAGES.get(cur_lang, {}).get("theme_names", {})
        display_name = theme_names.get(cur_theme, cur_theme.capitalize())
        self.setWindowTitle(f"{tr('app_title')} — {display_name} | PIN: {APP_CONFIG['pin']}")
        
        icon_path = get_resource_path("cult_altar.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        self.setStyleSheet(get_app_stylesheet())
        self.resize(1040, 680)
        
        root_widget = QWidget()
        root_widget.setObjectName("rootBg")
        root_widget.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        root_layout = QHBoxLayout(root_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        self.setCentralWidget(root_widget)

        # --- ЛЕВАЯ БОКОВАЯ ПАНЕЛЬ (ECLIPSE SIDEBAR) ---
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(215)
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(12, 16, 12, 14)
        sb_layout.setSpacing(6)

        brand_box = QVBoxLayout()
        brand_box.setContentsMargins(6, 0, 6, 4)
        brand_box.setSpacing(2)

        brand_row = QHBoxLayout()
        brand_row.setContentsMargins(0, 0, 0, 0)
        brand_row.setSpacing(6)
        brand_dot = QLabel("♛")
        brand_dot.setObjectName("brandDot")
        self.brand_lbl = QLabel(tr("app_title"))
        self.brand_lbl.setObjectName("brandTitle")
        brand_row.addWidget(brand_dot)
        brand_row.addWidget(self.brand_lbl)
        brand_row.addStretch()
        brand_box.addLayout(brand_row)

        brand_sub = QLabel("✦ CULT EDITION ✦")
        brand_sub.setObjectName("brandSub")
        brand_sub.setContentsMargins(24, 0, 0, 0)
        brand_box.addWidget(brand_sub)
        sb_layout.addLayout(brand_box)

        orn_top = QLabel("───── ✦ ─────")
        orn_top.setObjectName("cultOrnament")
        orn_top.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sb_layout.addWidget(orn_top)
        sb_layout.addSpacing(4)

        self.nav_btns = []
        nav_specs = [
            ("🕯  " + tr("tab_altar"), 0),
            ("🔔  " + tr("tab_omens"), 1),
            ("⚙  " + tr("tab_settings"), 2),
        ]
        for text, idx in nav_specs:
            btn = QPushButton(text)
            btn.setProperty("navBtn", True)
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked=False, i=idx: self.switch_section(i))
            sb_layout.addWidget(btn)
            self.nav_btns.append(btn)

        sb_layout.addSpacing(12)

        # Карточка подключения в сайдбаре
        conn_card = QFrame()
        conn_card.setObjectName("connCard")
        cc_layout = QVBoxLayout(conn_card)
        cc_layout.setContentsMargins(10, 10, 10, 10)
        cc_layout.setSpacing(7)

        self.clients_badge = QLabel(f"○ {tr('clients_waiting')}")
        self.clients_badge.setProperty("clientsState", "waiting")
        cc_layout.addWidget(self.clients_badge)

        self.pin_label = QLabel(f"🔑 PIN: {APP_CONFIG['pin']}")
        self.pin_label.setObjectName("pinBadge")
        cc_layout.addWidget(self.pin_label)

        self.ip_btn = QPushButton(f"{self.current_ip}:8888")
        self.ip_btn.setObjectName("ipBtn")
        self.ip_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.ip_btn.setToolTip(tr("copy_tooltip"))
        self.ip_btn.clicked.connect(self.copy_ip_link)
        cc_layout.addWidget(self.ip_btn)

        self.btn_qr = QPushButton("📱 QR")
        self.btn_qr.setObjectName("qrBtn")
        self.btn_qr.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_qr.setToolTip(tr("qr_tooltip"))
        self.btn_qr.clicked.connect(self.show_qr_dialog)
        cc_layout.addWidget(self.btn_qr)

        sb_layout.addWidget(conn_card)
        sb_layout.addStretch()

        orn_bot = QLabel("───── ✦ ─────")
        orn_bot.setObjectName("cultOrnament")
        orn_bot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sb_layout.addWidget(orn_bot)

        # Нижние ссылки: О проекте + GitHub
        links_row = QHBoxLayout()
        links_row.setContentsMargins(2, 0, 2, 2)
        links_row.setSpacing(4)
        self.btn_about = QPushButton("♡ " + tr("btn_about"))
        self.btn_about.setObjectName("flatLink")
        self.btn_about.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_about.clicked.connect(self.show_about_dialog)

        self.btn_github = QPushButton("↗ " + tr("btn_github"))
        self.btn_github.setObjectName("flatLink")
        self.btn_github.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_github.setToolTip(GITHUB_URL)
        self.btn_github.clicked.connect(lambda: webbrowser.open(GITHUB_URL))

        links_row.addWidget(self.btn_about, stretch=1)
        links_row.addWidget(self.btn_github)
        sb_layout.addLayout(links_row)

        # Быстрое переключение RU | EN и Тёмная / Светлая тема приложения
        lang_row = QHBoxLayout()
        lang_row.setContentsMargins(4, 2, 4, 0)
        lang_row.setSpacing(6)
        self.btn_quick_ru = QPushButton("RU")
        self.btn_quick_en = QPushButton("EN")
        for b_lang, code in ((self.btn_quick_ru, "ru"), (self.btn_quick_en, "en")):
            b_lang.setProperty("chipBtn", True)
            b_lang.setCursor(Qt.CursorShape.PointingHandCursor)
            b_lang.setFixedHeight(26)
            b_lang.clicked.connect(lambda checked=False, c=code: self.quick_switch_language(c))
            lang_row.addWidget(b_lang)

        lang_row.addStretch()

        self.btn_ui_mode = QPushButton()
        self.btn_ui_mode.setProperty("chipBtn", True)
        self.btn_ui_mode.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_ui_mode.setFixedHeight(26)
        self.btn_ui_mode.clicked.connect(self.toggle_ui_mode)
        lang_row.addWidget(self.btn_ui_mode)

        sb_layout.addLayout(lang_row)

        root_layout.addWidget(sidebar)

        # --- ПРАВАЯ РАБОЧАЯ ОБЛАСТЬ ---
        content_widget = QWidget()
        content_widget.setObjectName("contentBg")
        content_widget.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(18, 14, 18, 14)
        content_layout.setSpacing(10)

        top_bar = QHBoxLayout()
        self.section_title = QLabel(tr("tab_altar"))
        self.section_title.setObjectName("sectionTitle")

        self.res_badge = QLabel(f"📐 {APP_CONFIG['screen_w']}×{APP_CONFIG['screen_h']}")
        self.res_badge.setObjectName("resBadge")

        self.btn_deploy = QPushButton("🔥  " + tr("btn_deploy"))
        self.btn_deploy.setObjectName("deployBtn")
        self.btn_deploy.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_deploy.clicked.connect(self.deploy_to_phone)

        top_bar.addWidget(self.section_title)
        top_bar.addSpacing(10)
        top_bar.addWidget(self.res_badge)
        top_bar.addStretch()
        top_bar.addWidget(self.btn_deploy)
        content_layout.addLayout(top_bar)

        self.clients_timer = QTimer(self)
        self.clients_timer.timeout.connect(self.update_clients_badge)
        self.clients_timer.start(1500)
        self.update_clients_badge()

        self.tabs = QStackedWidget()
        self.tabs.setObjectName("contentBg")
        content_layout.addWidget(self.tabs, stretch=1)

        self.tab_altar = QWidget()
        self.tab_altar.setObjectName("contentBg")
        self.tab_altar.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.tab_omens = QWidget()
        self.tab_omens.setObjectName("contentBg")
        self.tab_omens.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.tab_settings = QWidget()
        self.tab_settings.setObjectName("contentBg")
        self.tab_settings.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        self.tabs.addWidget(self.tab_altar)
        self.tabs.addWidget(self.tab_omens)
        self.tabs.addWidget(self.tab_settings)

        root_layout.addWidget(content_widget, stretch=1)

        self.added_widgets = []
        self.notify_anchor = None
        self.current_page = 0
        self.undo_stack = []
        self.redo_stack = []

        self.init_altar_tab()
        self.init_omens_tab()
        self.init_settings_tab()

        # Горячие клавиши конструктора: Ctrl+Z / Ctrl+Y / Ctrl+D
        QShortcut(QKeySequence("Ctrl+Z"), self).activated.connect(self.undo_action)
        QShortcut(QKeySequence("Ctrl+Y"), self).activated.connect(self.redo_action)
        QShortcut(QKeySequence("Ctrl+Shift+Z"), self).activated.connect(self.redo_action)
        QShortcut(QKeySequence("Ctrl+D"), self).activated.connect(self.duplicate_selected_widgets)

        self.switch_section(0)
        self.update_quick_lang_buttons()
        self.update_ui_mode_button()

        if os.path.exists(PRESET_FILE):
            self.load_preset(silent=True)
        else:
            self.ensure_notify_anchor()

        if not APP_CONFIG.get("onboarding_done", False):
            QTimer.singleShot(300, lambda: self.show_onboarding(force=False))

    def show_onboarding(self, force=False):
        if not force and APP_CONFIG.get("onboarding_done", False):
            return
        dlg = OnboardingDialog(self)
        dlg.exec()

    def showEvent(self, event):
        super().showEvent(event)
        apply_windows_titlebar_theme(self)

    def repolish(self, widget):
        widget.style().unpolish(widget)
        widget.style().polish(widget)
        widget.update()

    def switch_section(self, idx):
        self.tabs.setCurrentIndex(idx)
        for i, btn in enumerate(self.nav_btns):
            btn.setChecked(i == idx)
        titles = [tr("tab_altar"), tr("tab_omens"), tr("tab_settings")]
        if 0 <= idx < len(titles):
            self.section_title.setText(titles[idx])
        if idx == 0 and hasattr(self, 'view') and self.view:
            QTimer.singleShot(20, self.view.fit_canvas)

    def update_quick_lang_buttons(self):
        cur = APP_CONFIG.get("language", "ru")
        self.btn_quick_ru.setProperty("chipActive", cur == "ru")
        self.btn_quick_en.setProperty("chipActive", cur == "en")
        self.repolish(self.btn_quick_ru)
        self.repolish(self.btn_quick_en)

    def update_ui_mode_button(self):
        if not hasattr(self, 'btn_ui_mode'):
            return
        is_light = (APP_CONFIG.get("ui_mode", "dark") == "light")
        self.btn_ui_mode.setText("☀" if is_light else "🌙")
        self.btn_ui_mode.setToolTip(tr("ui_light") if is_light else tr("ui_dark"))

    def toggle_ui_mode(self):
        new_mode = "light" if APP_CONFIG.get("ui_mode", "dark") == "dark" else "dark"
        self.apply_ui_mode(new_mode)

    def apply_ui_mode(self, mode):
        if mode not in ("dark", "light"):
            mode = "dark"
        APP_CONFIG["ui_mode"] = mode
        save_config(APP_CONFIG)
        self.setStyleSheet(get_app_stylesheet())
        apply_windows_titlebar_theme(self, is_dark=(mode != "light"))
        if hasattr(self, 'scene') and self.scene:
            outer_bg = "#d7dbe2" if mode == "light" else "#0e1017"
            self.scene.setBackgroundBrush(QBrush(QColor(outer_bg)))
        if hasattr(self, 'view') and self.view:
            self.view.viewport().update()
        self.update_ui_mode_button()
        self.update_quick_lang_buttons()
        self.update_clients_badge()
        self.update_page_buttons()
        if hasattr(self, 'btn_orient_h'):
            self.update_orientation_buttons(APP_CONFIG["screen_w"] >= APP_CONFIG["screen_h"])
        if hasattr(self, 'btn_autostart'):
            self.refresh_autostart_button()
        if hasattr(self, 'combo_ui_mode'):
            self.refresh_ui_mode_combo()
        if self.app_manager:
            self.app_manager.apply_tray_theme()

    def quick_switch_language(self, lang_code):
        if lang_code not in ALL_LANGUAGES or lang_code == APP_CONFIG.get("language"):
            return
        idx = self.combo_lang.findData(lang_code)
        if idx >= 0:
            self.combo_lang.setCurrentIndex(idx)

    def init_altar_tab(self):
        layout = QVBoxLayout(self.tab_altar)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(10)

        # Компактная строка управления страницами и пресетами
        action_bar = QHBoxLayout()
        action_bar.setSpacing(6)

        self.lbl_page = QLabel(tr("lbl_page"))
        self.lbl_page.setProperty("muted", True)
        action_bar.addWidget(self.lbl_page)
        self.page_btns = []
        for p_idx in range(3):
            btn_p = QPushButton(str(p_idx + 1))
            btn_p.setCheckable(True)
            btn_p.setFixedSize(32, 28)
            btn_p.clicked.connect(lambda checked=False, idx=p_idx: self.switch_page(idx))
            action_bar.addWidget(btn_p)
            self.page_btns.append(btn_p)

        action_bar.addSpacing(10)
        self.btn_undo = QPushButton("↩")
        self.btn_undo.setFixedSize(32, 28)
        self.btn_undo.setToolTip("Отменить (Ctrl+Z)")
        self.btn_undo.clicked.connect(self.undo_action)
        self.btn_redo = QPushButton("↪")
        self.btn_redo.setFixedSize(32, 28)
        self.btn_redo.setToolTip("Повторить (Ctrl+Y)")
        self.btn_redo.clicked.connect(self.redo_action)
        action_bar.addWidget(self.btn_undo)
        action_bar.addWidget(self.btn_redo)

        action_bar.addStretch()

        self.btn_save = QPushButton("💾 " + tr("btn_save_preset"))
        self.btn_save.clicked.connect(self.save_preset)
        self.btn_load = QPushButton("📂 " + tr("btn_load_preset"))
        self.btn_load.clicked.connect(self.load_preset)
        self.btn_del_sel = QPushButton("🗑 " + tr("btn_del_selected"))
        self.btn_del_sel.setObjectName("dangerBtn")
        self.btn_del_sel.clicked.connect(self.delete_selected_widgets)
        self.btn_clear = QPushButton("✕ " + tr("btn_clear_canvas"))
        self.btn_clear.setObjectName("dangerBtn")
        self.btn_clear.clicked.connect(self.clear_canvas)

        action_bar.addWidget(self.btn_save)
        action_bar.addWidget(self.btn_load)
        action_bar.addSpacing(8)
        action_bar.addWidget(self.btn_del_sel)
        action_bar.addWidget(self.btn_clear)
        layout.addLayout(action_bar)
        self.update_page_buttons()

        # Единая аккуратная карточка добавления виджетов
        palette_card = QFrame()
        palette_card.setObjectName("widgetPalette")
        pal_layout = QVBoxLayout(palette_card)
        pal_layout.setContentsMargins(12, 8, 12, 10)
        pal_layout.setSpacing(6)

        self.lbl_add_widgets = QLabel(tr("lbl_add_widgets"))
        self.lbl_add_widgets.setProperty("cardTitle", True)
        pal_layout.addWidget(self.lbl_add_widgets)

        tools_row1 = QHBoxLayout()
        tools_row1.setSpacing(6)
        self.btn_clock = QPushButton(tr("w_clock"))
        self.btn_clock.clicked.connect(lambda: self.add_themed_widget("clock", "12:00:00", 195, 75))
        self.btn_cpu = QPushButton(tr("w_cpu"))
        self.btn_cpu.clicked.connect(lambda: self.add_themed_widget("cpu", "45%", 175, 88))
        self.btn_ram = QPushButton(tr("w_ram"))
        self.btn_ram.clicked.connect(lambda: self.add_themed_widget("ram", "60%", 175, 88))
        self.btn_disk = QPushButton(tr("w_disk"))
        self.btn_disk.clicked.connect(lambda: self.add_themed_widget("disk", "72%", 175, 88))
        self.btn_uptime = QPushButton(tr("w_uptime"))
        self.btn_uptime.clicked.connect(lambda: self.add_themed_widget("uptime", "4ч 15м", 175, 75))
        self.btn_battery = QPushButton(tr("w_battery"))
        self.btn_battery.clicked.connect(lambda: self.add_themed_widget("battery", "85%", 175, 88))
        self.btn_temp = QPushButton(tr("w_temp"))
        self.btn_temp.clicked.connect(lambda: self.add_themed_widget("temp", "52° / 44°", 175, 88))

        for b in (self.btn_clock, self.btn_cpu, self.btn_ram, self.btn_disk, self.btn_uptime, self.btn_battery, self.btn_temp):
            tools_row1.addWidget(b)
        pal_layout.addLayout(tools_row1)

        tools_row2 = QHBoxLayout()
        tools_row2.setSpacing(6)
        self.btn_network = QPushButton(tr("w_network"))
        self.btn_network.clicked.connect(lambda: self.add_themed_widget("network", "↓ 12.4M  ↑ 1.2M", 195, 75))
        self.btn_spotify = QPushButton(tr("w_spotify"))
        self.btn_spotify.clicked.connect(lambda: self.add_themed_widget("spotify", "⏮   ⏯   ⏭", 240, 95))
        self.btn_volume = QPushButton(tr("w_volume"))
        self.btn_volume.clicked.connect(lambda: self.add_themed_widget("volume", "🔉  🔇  🔊", 195, 80))
        self.btn_app = QPushButton(tr("w_launcher"))
        self.btn_app.clicked.connect(self.add_launcher_widget)
        self.btn_img = QPushButton(tr("w_image"))
        self.btn_img.clicked.connect(self.add_image_widget)
        self.btn_omen = QPushButton(tr("w_omen"))
        self.btn_omen.clicked.connect(self.add_omen_widget)

        for b in (self.btn_network, self.btn_spotify, self.btn_volume, self.btn_app, self.btn_img, self.btn_omen):
            tools_row2.addWidget(b)
        pal_layout.addLayout(tools_row2)

        layout.addWidget(palette_card)

        # Холст без лишней внешней подложки — закруглённый экран смартфона
        canvas_frame = QFrame()
        canvas_frame.setObjectName("canvasFrame")
        cf_layout = QVBoxLayout(canvas_frame)
        cf_layout.setContentsMargins(0, 0, 0, 0)

        sw, sh = APP_CONFIG["screen_w"], APP_CONFIG["screen_h"]
        cur_t = APP_CONFIG.get("theme", "cult")
        theme_cfg = THEMES.get(cur_t, THEMES["cult"])
        outer_bg = "#d7dbe2" if APP_CONFIG.get("ui_mode", "dark") == "light" else "#0e1017"
        self.scene = AltarGraphicsScene(0, 0, sw, sh)
        self.scene.editor_ref = self
        self.scene.setBackgroundBrush(QBrush(QColor(outer_bg)))
        self.border_rect = self.scene.addRect(
            0, 0, sw, sh,
            QPen(Qt.PenStyle.NoPen),
            QBrush(QColor(theme_cfg.get("scene_bg", "#161216")))
        )
        self.border_rect.setZValue(-100)
        
        self.view = AltarGraphicsView(self.scene)
        self.view.setStyleSheet("border: none; background: transparent;")
        self.view.setMinimumSize(520, 320)
        cf_layout.addWidget(self.view)
        layout.addWidget(canvas_frame, stretch=1)

    def get_canvas_scale(self):
        short_side = min(APP_CONFIG["screen_w"], APP_CONFIG["screen_h"])
        return max(1.0, short_side / 360.0)

    def scaled_widget_size(self, width, height):
        sc = self.get_canvas_scale()
        sw = min(APP_CONFIG["screen_w"], max(50, int(round(width * sc))))
        sh = min(APP_CONFIG["screen_h"], max(50, int(round(height * sc))))
        return sw, sh

    def update_clients_badge(self):
        if not hasattr(self, 'clients_badge'):
            return
        cnt = len(authenticated_phones)
        if cnt > 0:
            self.clients_badge.setText(f"● {tr('clients_connected')}: {cnt}")
            self.clients_badge.setProperty("clientsState", "connected")
        else:
            self.clients_badge.setText(f"○ {tr('clients_waiting')}")
            self.clients_badge.setProperty("clientsState", "waiting")
        self.repolish(self.clients_badge)

    def update_page_buttons(self):
        if not hasattr(self, 'page_btns'):
            return
        for idx, btn in enumerate(self.page_btns):
            is_cur = (idx == self.current_page)
            btn.setChecked(is_cur)
            btn.setProperty("activeToggle", is_cur)
            self.repolish(btn)

    def switch_page(self, page_idx):
        self.current_page = int(page_idx)
        self.update_page_buttons()
        self.scene.clearSelection()
        self.scene.clear_guides()
        for card in self.added_widgets:
            card.setVisible(getattr(card, "page", 0) == self.current_page)
        self.update_anchor_visibility()

    def push_undo_snapshot(self, snapshot=None):
        snap = snapshot if snapshot is not None else self.build_layout_list()
        if self.undo_stack and self.undo_stack[-1] == snap:
            return
        self.undo_stack.append(snap)
        if len(self.undo_stack) > 40:
            self.undo_stack.pop(0)
        self.redo_stack.clear()

    def restore_layout_snapshot(self, data):
        self.clear_canvas(record_undo=False)
        cur_t = APP_CONFIG.get("theme", "cult")
        cur_l = APP_CONFIG.get("language", "ru")
        for item in data:
            if item["type"] == "notify_anchor":
                self.ensure_notify_anchor(item["x"], item["y"], item["w"], item["h"], page=int(item.get("page", 0)))
                continue
            app_id = item.get("id")
            app_path = item.get("path")
            media_file = item.get("file")
            if item["type"] == "launcher" and app_id and app_path:
                registered_apps[app_id] = app_path
            card_title = get_theme_title(item["type"], cur_t, cur_l) if item["type"] != "image" else item.get("title", "ИКОНА")
            self.add_widget(
                item["type"], card_title, item.get("label", ""), item.get("color", "#e6b800"),
                item["w"], item["h"], item["x"], item["y"], app_id, app_path, media_file,
                page=int(item.get("page", 0)),
                custom_title=item.get("custom_title"),
                custom_color=item.get("custom_color"),
                custom_bg=item.get("custom_bg"),
                show_seconds=item.get("show_seconds", True),
                show_date=item.get("show_date", False)
            )
        self.update_anchor_visibility()

    def undo_action(self):
        if self.tabs.currentWidget() != self.tab_altar or not self.undo_stack:
            return
        self.redo_stack.append(self.build_layout_list())
        prev = self.undo_stack.pop()
        self.restore_layout_snapshot(prev)

    def redo_action(self):
        if self.tabs.currentWidget() != self.tab_altar or not self.redo_stack:
            return
        self.undo_stack.append(self.build_layout_list())
        nxt = self.redo_stack.pop()
        self.restore_layout_snapshot(nxt)

    def duplicate_selected_widgets(self):
        if self.tabs.currentWidget() != self.tab_altar:
            return
        selected = [i for i in self.scene.selectedItems() if isinstance(i, CultWidgetCard) and i.w_type != "notify_anchor"]
        if not selected:
            return
        self.push_undo_snapshot()
        self.scene.clearSelection()
        sw, sh = APP_CONFIG["screen_w"], APP_CONFIG["screen_h"]
        for item in selected:
            nx = min(max(0, int(item.x()) + 20), max(0, sw - item.card_w))
            ny = min(max(0, int(item.y()) + 20), max(0, sh - item.card_h))
            new_app_id = item.app_id
            if item.w_type == "launcher" and item.app_path:
                new_app_id = f"app_{random.randint(10000, 99999)}"
                registered_apps[new_app_id] = item.app_path
            self.add_widget(
                item.w_type, item.card_title, item.label_text, item.accent_color,
                item.card_w, item.card_h, x=nx, y=ny,
                app_id=new_app_id, app_path=item.app_path, media_file=item.media_file,
                page=self.current_page,
                custom_title=item.custom_title,
                custom_color=item.custom_color,
                custom_bg=item.custom_bg,
                show_seconds=item.show_seconds,
                show_date=item.show_date
            )
            if self.added_widgets:
                self.added_widgets[-1].setSelected(True)

    def customize_widget_card(self, card):
        dlg = WidgetSettingsDialog(self, card)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.push_undo_snapshot()
            card.custom_title = dlg.edit_title.text().strip() or None
            if dlg.edit_label is not None and dlg.edit_label.text().strip():
                card.label_text = dlg.edit_label.text().strip()
            card.custom_color = dlg.chosen_color
            card.custom_bg = dlg.chosen_bg
            if dlg.chk_seconds is not None:
                card.show_seconds = dlg.chk_seconds.isChecked()
            if dlg.chk_date is not None:
                card.show_date = dlg.chk_date.isChecked()
            card.update_theme_style(APP_CONFIG.get("theme", "cult"), APP_CONFIG.get("language", "ru"))

    def add_themed_widget(self, w_type, default_val, width, height):
        self.push_undo_snapshot()
        cur_t = APP_CONFIG.get("theme", "cult")
        title = get_theme_title(w_type)
        accent = THEMES.get(cur_t, THEMES["cult"]).get("accents", {}).get(w_type, "#e6b800")
        sw, sh = self.scaled_widget_size(width, height)
        self.add_widget(w_type, title, default_val, accent, sw, sh, page=self.current_page)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            if self.tabs.currentWidget() == self.tab_altar:
                self.delete_selected_widgets()
                return
        super().keyPressEvent(event)

    def delete_selected_widgets(self):
        selected = self.scene.selectedItems()
        cards_to_del = [item for item in selected if isinstance(item, CultWidgetCard)]
        if cards_to_del:
            self.push_undo_snapshot()
        removed_any = False
        for item in cards_to_del:
            if item.movie:
                item.movie.stop()
            if item.w_type == "launcher" and item.app_id in registered_apps:
                del registered_apps[item.app_id]
            self.scene.removeItem(item)
            if item in self.added_widgets:
                self.added_widgets.remove(item)
            if item is self.notify_anchor:
                self.notify_anchor = None
            removed_any = True
        self.scene.clear_guides()
        if not removed_any and not selected:
            QMessageBox.information(self, tr("btn_del_selected"), tr("delete_selected_prompt"))

    def add_omen_widget(self):
        for card in self.added_widgets:
            if card.w_type == "notify_anchor" and getattr(card, "page", 0) == self.current_page:
                self.scene.clearSelection()
                card.setSelected(True)
                return
        self.push_undo_snapshot()
        sw, sh = self.scaled_widget_size(90, 90)
        side = min(sw, sh)
        x = max(0, APP_CONFIG["screen_w"] - side - 15)
        y = 15
        self.add_widget("notify_anchor", "ЗНАМЕНИЕ", "", "#e6b800", side, side, x=x, y=y, page=self.current_page)

    def ensure_notify_anchor(self, x=None, y=None, w=90, h=90, page=0):
        for card in self.added_widgets:
            if card.w_type == "notify_anchor" and getattr(card, "page", 0) == page:
                return
        side = min(w, h)
        sw, sh = APP_CONFIG["screen_w"], APP_CONFIG["screen_h"]
        if x is None:
            x = max(0, sw - side - 15)
        if y is None:
            y = 15
        self.add_widget("notify_anchor", "ЗНАМЕНИЕ", "", "#e6b800", side, side, x=x, y=y, page=page)

    def update_anchor_visibility(self):
        any_enabled = (
            APP_CONFIG.get("notify_telegram") or
            APP_CONFIG.get("notify_discord") or
            APP_CONFIG.get("notify_steam")
        )
        for card in self.added_widgets:
            if card.w_type == "notify_anchor":
                card.setVisible(bool(any_enabled) and getattr(card, "page", 0) == self.current_page)

    def make_card(self, title_text):
        card = QFrame()
        card.setProperty("card", True)
        c_layout = QVBoxLayout(card)
        c_layout.setContentsMargins(16, 14, 16, 14)
        c_layout.setSpacing(10)
        hdr = QLabel(title_text)
        hdr.setProperty("cardTitle", True)
        c_layout.addWidget(hdr)
        return card, c_layout, hdr

    def make_divider(self):
        line = QFrame()
        line.setProperty("divider", True)
        return line

    def init_omens_tab(self):
        layout = QVBoxLayout(self.tab_omens)
        layout.setContentsMargins(0, 6, 0, 0)
        layout.setSpacing(12)

        self.omens_info_lbl = QLabel(tr("omens_info"))
        self.omens_info_lbl.setWordWrap(True)
        self.omens_info_lbl.setProperty("muted", True)
        layout.addWidget(self.omens_info_lbl)

        self.omens_card, g_layout, self.omens_group_hdr = self.make_card(tr("omens_group"))

        row_tg = QHBoxLayout()
        self.chk_tg = QCheckBox(tr("omen_tg"))
        self.chk_tg.setChecked(APP_CONFIG.get("notify_telegram", True))
        self.chk_tg.stateChanged.connect(self.on_notify_toggle)
        self.btn_test_tg = QPushButton(tr("btn_test_omen"))
        self.btn_test_tg.clicked.connect(lambda: self.send_test_notification("telegram"))
        row_tg.addWidget(self.chk_tg)
        row_tg.addStretch()
        row_tg.addWidget(self.btn_test_tg)
        g_layout.addLayout(row_tg)

        g_layout.addWidget(self.make_divider())

        row_dc = QHBoxLayout()
        self.chk_dc = QCheckBox(tr("omen_dc"))
        self.chk_dc.setChecked(APP_CONFIG.get("notify_discord", True))
        self.chk_dc.stateChanged.connect(self.on_notify_toggle)
        self.btn_test_dc = QPushButton(tr("btn_test_omen"))
        self.btn_test_dc.clicked.connect(lambda: self.send_test_notification("discord"))
        row_dc.addWidget(self.chk_dc)
        row_dc.addStretch()
        row_dc.addWidget(self.btn_test_dc)
        g_layout.addLayout(row_dc)

        g_layout.addWidget(self.make_divider())

        row_st = QHBoxLayout()
        self.chk_st = QCheckBox(tr("omen_st"))
        self.chk_st.setChecked(APP_CONFIG.get("notify_steam", True))
        self.chk_st.stateChanged.connect(self.on_notify_toggle)
        self.btn_test_st = QPushButton(tr("btn_test_omen"))
        self.btn_test_st.clicked.connect(lambda: self.send_test_notification("steam"))
        row_st.addWidget(self.chk_st)
        row_st.addStretch()
        row_st.addWidget(self.btn_test_st)
        g_layout.addLayout(row_st)

        layout.addWidget(self.omens_card)
        layout.addStretch()

    def on_notify_toggle(self):
        APP_CONFIG["notify_telegram"] = self.chk_tg.isChecked()
        APP_CONFIG["notify_discord"] = self.chk_dc.isChecked()
        APP_CONFIG["notify_steam"] = self.chk_st.isChecked()
        save_config(APP_CONFIG)
        self.update_anchor_visibility()

    def send_test_notification(self, app_name):
        if not authenticated_phones:
            QMessageBox.warning(self, tr("tab_omens"), tr("omen_no_connection"))
            return
        msg = json.dumps({"action": "notify", "app": app_name})
        if ws_loop and ws_loop.is_running():
            asyncio.run_coroutine_threadsafe(broadcast_message(msg), ws_loop)

    def init_settings_tab(self):
        outer_layout = QVBoxLayout(self.tab_settings)
        outer_layout.setContentsMargins(0, 4, 0, 0)

        scroll = QScrollArea()
        scroll.setObjectName("settingsScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.viewport().setObjectName("contentBg")
        scroll.viewport().setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        container = QWidget()
        container.setObjectName("contentBg")
        container.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 2, 6, 12)
        layout.setSpacing(12)

        # Карточка 1: ОФОРМЛЕНИЕ (Тема приложения, Язык, Тема смартфона, Шрифт)
        app_card, ac_layout, self.hdr_appearance = self.make_card(tr("sec_appearance"))

        row_ui_mode = QHBoxLayout()
        self.lbl_ui_mode = QLabel(tr("sec_ui_mode") + ":")
        self.lbl_ui_mode.setFixedWidth(150)
        self.combo_ui_mode = QComboBox()
        self.refresh_ui_mode_combo()
        self.combo_ui_mode.currentIndexChanged.connect(self.on_ui_mode_changed)
        row_ui_mode.addWidget(self.lbl_ui_mode)
        row_ui_mode.addWidget(self.combo_ui_mode, stretch=1)
        ac_layout.addLayout(row_ui_mode)

        row_lang = QHBoxLayout()
        self.lbl_lang = QLabel(tr("sec_lang") + ":")
        self.lbl_lang.setFixedWidth(150)
        self.combo_lang = QComboBox()
        self.refresh_lang_combo()
        self.combo_lang.currentIndexChanged.connect(self.on_language_changed)
        row_lang.addWidget(self.lbl_lang)
        row_lang.addWidget(self.combo_lang, stretch=1)
        ac_layout.addLayout(row_lang)

        row_theme = QHBoxLayout()
        self.lbl_theme = QLabel(tr("sec_theme") + ":")
        self.lbl_theme.setFixedWidth(150)
        self.combo_theme = QComboBox()
        self.refresh_theme_combo()
        self.combo_theme.currentIndexChanged.connect(self.on_theme_changed)
        row_theme.addWidget(self.lbl_theme)
        row_theme.addWidget(self.combo_theme, stretch=1)
        ac_layout.addLayout(row_theme)

        row_font = QHBoxLayout()
        self.lbl_font = QLabel(tr("sec_font") + ":")
        self.lbl_font.setFixedWidth(150)
        self.combo_font = QComboBox()
        self.refresh_font_combo()
        self.combo_font.currentIndexChanged.connect(self.on_font_changed)
        row_font.addWidget(self.lbl_font)
        row_font.addWidget(self.combo_font, stretch=1)
        ac_layout.addLayout(row_font)

        layout.addWidget(app_card)

        # Карточка 2: ЭКРАН СМАРТФОНА
        screen_card, sg_layout, self.hdr_canvas = self.make_card(tr("sec_canvas"))

        preset_row = QHBoxLayout()
        self.lbl_preset = QLabel(tr("lbl_profile"))
        self.lbl_preset.setFixedWidth(150)
        preset_row.addWidget(self.lbl_preset)
        self.combo_presets = QComboBox()
        self.refresh_presets_combo()
        self.combo_presets.currentIndexChanged.connect(self.on_preset_selected)
        preset_row.addWidget(self.combo_presets, stretch=1)
        sg_layout.addLayout(preset_row)

        orient_row = QHBoxLayout()
        self.lbl_orient = QLabel(tr("lbl_orientation"))
        self.lbl_orient.setFixedWidth(150)
        orient_row.addWidget(self.lbl_orient)
        self.btn_orient_h = QPushButton(tr("orient_h"))
        self.btn_orient_h.setCheckable(True)
        self.btn_orient_v = QPushButton(tr("orient_v"))
        self.btn_orient_v.setCheckable(True)
        self.btn_orient_h.clicked.connect(lambda: self.set_orientation(horizontal=True))
        self.btn_orient_v.clicked.connect(lambda: self.set_orientation(horizontal=False))
        orient_row.addWidget(self.btn_orient_h)
        orient_row.addWidget(self.btn_orient_v)
        orient_row.addStretch()
        sg_layout.addLayout(orient_row)
        self.update_orientation_buttons(APP_CONFIG["screen_w"] >= APP_CONFIG["screen_h"])

        custom_row = QHBoxLayout()
        self.lbl_w = QLabel(tr("lbl_width"))
        self.lbl_w.setFixedWidth(150)
        custom_row.addWidget(self.lbl_w)
        self.spin_w = QSpinBox()
        self.spin_w.setButtonSymbols(QSpinBox.ButtonSymbols.NoButtons)
        self.spin_w.setRange(240, 4096)
        self.spin_w.setValue(APP_CONFIG["screen_w"])
        custom_row.addWidget(self.spin_w)

        custom_row.addSpacing(10)
        self.lbl_h = QLabel(tr("lbl_height"))
        custom_row.addWidget(self.lbl_h)
        self.spin_h = QSpinBox()
        self.spin_h.setButtonSymbols(QSpinBox.ButtonSymbols.NoButtons)
        self.spin_h.setRange(240, 4096)
        self.spin_h.setValue(APP_CONFIG["screen_h"])
        custom_row.addWidget(self.spin_h)

        custom_row.addStretch()
        self.btn_apply_res = QPushButton(tr("btn_apply_res"))
        self.btn_apply_res.setProperty("accentBtn", True)
        self.btn_apply_res.clicked.connect(self.apply_screen_size)
        custom_row.addWidget(self.btn_apply_res)
        sg_layout.addLayout(custom_row)

        sg_layout.addWidget(self.make_divider())

        dimmer_row = QHBoxLayout()
        self.lbl_dimmer = QLabel(tr("lbl_dimmer"))
        self.lbl_dimmer.setFixedWidth(150)
        dimmer_row.addWidget(self.lbl_dimmer)
        self.combo_dimmer = QComboBox()
        self.refresh_dimmer_combo()
        self.combo_dimmer.currentIndexChanged.connect(self.on_display_opts_changed)
        dimmer_row.addWidget(self.combo_dimmer, stretch=1)
        sg_layout.addLayout(dimmer_row)

        oled_row = QHBoxLayout()
        oled_row.setSpacing(16)
        self.chk_oled_shift = QCheckBox(tr("chk_oled_shift"))
        self.chk_oled_shift.setChecked(bool(APP_CONFIG.get("oled_shift", False)))
        self.chk_oled_shift.stateChanged.connect(self.on_display_opts_changed)
        self.chk_oled_black = QCheckBox(tr("chk_oled_black"))
        self.chk_oled_black.setChecked(bool(APP_CONFIG.get("oled_black", False)))
        self.chk_oled_black.stateChanged.connect(self.on_display_opts_changed)
        oled_row.addWidget(self.chk_oled_shift)
        oled_row.addWidget(self.chk_oled_black)
        oled_row.addStretch()
        sg_layout.addLayout(oled_row)

        layout.addWidget(screen_card)

        # Карточка 3: СЕТЬ И ДОСТУП (IP + PIN)
        net_card, ng_layout, self.hdr_net = self.make_card(tr("sec_net"))

        net_row = QHBoxLayout()
        self.lbl_adapter = QLabel(tr("lbl_adapter"))
        self.lbl_adapter.setFixedWidth(150)
        net_row.addWidget(self.lbl_adapter)
        self.combo_ip = QComboBox()
        self.combo_ip.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.combo_ip.setMinimumContentsLength(16)
        self.refresh_ip_combo()
        self.combo_ip.currentIndexChanged.connect(self.on_ip_selected)
        net_row.addWidget(self.combo_ip, stretch=1)

        self.btn_refresh_ips = QPushButton(tr("btn_refresh"))
        self.btn_refresh_ips.setToolTip(tr("refresh_ip_tooltip"))
        self.btn_refresh_ips.clicked.connect(self.refresh_ip_combo)
        net_row.addWidget(self.btn_refresh_ips)
        ng_layout.addLayout(net_row)

        self.lbl_ip_hint = QLabel(tr("lbl_adapter_hint"))
        self.lbl_ip_hint.setWordWrap(True)
        self.lbl_ip_hint.setProperty("muted", True)
        ng_layout.addWidget(self.lbl_ip_hint)

        ng_layout.addWidget(self.make_divider())

        pin_row = QHBoxLayout()
        self.settings_pin_lbl = QLabel(f"{tr('pin_current')}  {APP_CONFIG['pin']}")
        self.settings_pin_lbl.setObjectName("pinBadge")
        self.btn_regen_pin = QPushButton(tr("btn_regen_pin"))
        self.btn_regen_pin.clicked.connect(self.regenerate_pin)
        pin_row.addWidget(self.settings_pin_lbl)
        pin_row.addStretch()
        pin_row.addWidget(self.btn_regen_pin)
        ng_layout.addLayout(pin_row)

        layout.addWidget(net_card)

        # Карточка 4: СИСТЕМА (Автозапуск + Steam Deck)
        sys_card, sc_layout, self.hdr_system = self.make_card(tr("sec_system"))

        ag_layout = QHBoxLayout()
        self.ag_lbl = QLabel(tr("autostart_linux_lbl") if IS_LINUX else tr("autostart_lbl"))
        self.ag_lbl.setWordWrap(True)
        self.btn_autostart = QPushButton()
        self.btn_autostart.clicked.connect(self.toggle_autostart)
        self.refresh_autostart_button()
        ag_layout.addWidget(self.ag_lbl, stretch=1)
        ag_layout.addWidget(self.btn_autostart)
        sc_layout.addLayout(ag_layout)

        sc_layout.addWidget(self.make_divider())

        steam_row = QHBoxLayout()
        self.lbl_steam_hint = QLabel(tr("steam_lbl"))
        self.lbl_steam_hint.setWordWrap(True)
        self.btn_steam = QPushButton(tr("btn_add_to_steam"))
        self.btn_steam.clicked.connect(self.on_add_to_steam_clicked)
        steam_row.addWidget(self.lbl_steam_hint, stretch=1)
        steam_row.addWidget(self.btn_steam)
        sc_layout.addLayout(steam_row)

        layout.addWidget(sys_card)
        layout.addStretch()
        scroll.setWidget(container)
        outer_layout.addWidget(scroll)

    def refresh_ui_mode_combo(self):
        if not hasattr(self, 'combo_ui_mode'):
            return
        self.combo_ui_mode.blockSignals(True)
        self.combo_ui_mode.clear()
        self.combo_ui_mode.addItem("🌙  " + tr("ui_dark"), "dark")
        self.combo_ui_mode.addItem("☀  " + tr("ui_light"), "light")
        cur_mode = APP_CONFIG.get("ui_mode", "dark")
        self.combo_ui_mode.setCurrentIndex(1 if cur_mode == "light" else 0)
        self.combo_ui_mode.blockSignals(False)

    def on_ui_mode_changed(self):
        mode = self.combo_ui_mode.currentData()
        if mode and mode != APP_CONFIG.get("ui_mode", "dark"):
            self.apply_ui_mode(mode)

    def refresh_dimmer_combo(self):
        if not hasattr(self, 'combo_dimmer'):
            return
        self.combo_dimmer.blockSignals(True)
        self.combo_dimmer.clear()
        items = [
            (100, tr("dimmer_100")),
            (75, tr("dimmer_75")),
            (50, tr("dimmer_50")),
            (25, tr("dimmer_25")),
        ]
        cur_dim = int(APP_CONFIG.get("dimmer", 100))
        sel = 0
        for idx, (val, label) in enumerate(items):
            self.combo_dimmer.addItem(label, val)
            if abs(cur_dim - val) <= 12:
                sel = idx
        self.combo_dimmer.setCurrentIndex(sel)
        self.combo_dimmer.blockSignals(False)

    def on_display_opts_changed(self):
        dim_val = self.combo_dimmer.currentData() if hasattr(self, 'combo_dimmer') else 100
        if dim_val is None:
            dim_val = 100
        oled_shift = bool(self.chk_oled_shift.isChecked()) if hasattr(self, 'chk_oled_shift') else False
        oled_black = bool(self.chk_oled_black.isChecked()) if hasattr(self, 'chk_oled_black') else False
        APP_CONFIG["dimmer"] = int(dim_val)
        APP_CONFIG["oled_shift"] = oled_shift
        APP_CONFIG["oled_black"] = oled_black
        save_config(APP_CONFIG)
        msg = json.dumps({
            "action": "set_display_opts",
            "dimmer": int(dim_val),
            "oled_shift": oled_shift,
            "oled_black": oled_black
        }, ensure_ascii=False)
        if ws_loop and ws_loop.is_running():
            asyncio.run_coroutine_threadsafe(broadcast_message(msg), ws_loop)

    def refresh_lang_combo(self):
        self.combo_lang.blockSignals(True)
        self.combo_lang.clear()
        cur_lang = APP_CONFIG.get("language", "ru")
        sel_idx = 0
        i = 0
        for code, info in ALL_LANGUAGES.items():
            name = info.get("name", code)
            self.combo_lang.addItem(f"{name} ({code})", code)
            if code == cur_lang:
                sel_idx = i
            i += 1
        self.combo_lang.setCurrentIndex(sel_idx)
        self.combo_lang.blockSignals(False)

    def refresh_theme_combo(self):
        self.combo_theme.blockSignals(True)
        self.combo_theme.clear()
        cur_theme = APP_CONFIG.get("theme", "cult")
        cur_lang = APP_CONFIG.get("language", "ru")
        theme_names = ALL_LANGUAGES.get(cur_lang, {}).get("theme_names", {})
        sel_idx = 0
        for i, t_key in enumerate(["eclipse", "cult", "stardew", "twilight", "crimson", "minecraft"]):
            display_name = theme_names.get(t_key, THEMES.get(t_key, {}).get("id", t_key).capitalize())
            self.combo_theme.addItem(display_name, t_key)
            if t_key == cur_theme:
                sel_idx = i
        self.combo_theme.setCurrentIndex(sel_idx)
        self.combo_theme.blockSignals(False)

    def refresh_font_combo(self):
        self.combo_font.blockSignals(True)
        self.combo_font.clear()
        cur_font = APP_CONFIG.get("font", "auto")
        font_items = [
            ("auto", tr("font_auto")),
            ("sans", tr("font_sans")),
            ("serif", tr("font_serif")),
            ("mono", tr("font_mono")),
            ("display", tr("font_display")),
            ("iphone_bold", tr("font_iphone_bold")),
            ("ultra_bold", tr("font_ultra_bold")),
            ("smooth", tr("font_smooth")),
            ("thin", tr("font_thin")),
            ("elegant", tr("font_elegant")),
            ("minecraft", tr("font_minecraft")),
        ]
        sel_idx = 0
        for i, (f_key, f_label) in enumerate(font_items):
            self.combo_font.addItem(f_label, f_key)
            if f_key == cur_font:
                sel_idx = i
        self.combo_font.setCurrentIndex(sel_idx)
        self.combo_font.blockSignals(False)

    def on_font_changed(self):
        new_font = self.combo_font.currentData()
        if not new_font or new_font == APP_CONFIG.get("font"):
            return
        APP_CONFIG["font"] = new_font
        save_config(APP_CONFIG)
        for card in self.added_widgets:
            card.update_inner_layout()
        msg = json.dumps({
            "action": "set_font",
            "font": new_font
        }, ensure_ascii=False)
        if ws_loop and ws_loop.is_running():
            asyncio.run_coroutine_threadsafe(broadcast_message(msg), ws_loop)

    def refresh_presets_combo(self):
        self.combo_presets.blockSignals(True)
        self.combo_presets.clear()
        self.combo_presets.addItem(tr("profile_phone_h"), (640, 360))
        self.combo_presets.addItem(tr("profile_phone_modern"), (780, 360))
        self.combo_presets.addItem(tr("profile_phone_wide"), (800, 360))
        self.combo_presets.addItem(tr("profile_tablet_h"), (1024, 600))
        self.combo_presets.blockSignals(False)

    def on_language_changed(self):
        new_lang = self.combo_lang.currentData()
        if not new_lang or new_lang == APP_CONFIG.get("language"):
            return
        APP_CONFIG["language"] = new_lang
        save_config(APP_CONFIG)
        self.retranslate_ui()
        lang_dict = ALL_LANGUAGES.get(new_lang, ALL_LANGUAGES.get("ru", {}))
        theme = APP_CONFIG.get("theme", "cult")
        theme_titles = lang_dict.get("theme_titles", {}).get(theme, {})
        web_trans = lang_dict.get("web", {})
        msg = json.dumps({
            "action": "set_language",
            "lang": new_lang,
            "translations": web_trans,
            "theme_titles": theme_titles
        }, ensure_ascii=False)
        if ws_loop and ws_loop.is_running():
            asyncio.run_coroutine_threadsafe(broadcast_message(msg), ws_loop)

    def on_theme_changed(self):
        new_theme = self.combo_theme.currentData()
        if not new_theme or new_theme == APP_CONFIG.get("theme"):
            return
        APP_CONFIG["theme"] = new_theme
        save_config(APP_CONFIG)
        self.apply_theme(new_theme)
        lang_code = APP_CONFIG.get("language", "ru")
        lang_dict = ALL_LANGUAGES.get(lang_code, ALL_LANGUAGES.get("ru", {}))
        theme_titles = lang_dict.get("theme_titles", {}).get(new_theme, {})
        msg = json.dumps({
            "action": "set_theme",
            "theme": new_theme,
            "theme_titles": theme_titles
        }, ensure_ascii=False)
        if ws_loop and ws_loop.is_running():
            asyncio.run_coroutine_threadsafe(broadcast_message(msg), ws_loop)

    def apply_theme(self, theme_code):
        theme_cfg = THEMES.get(theme_code, THEMES["cult"])
        if hasattr(self, 'border_rect') and self.border_rect:
            self.border_rect.setPen(QPen(Qt.PenStyle.NoPen))
            self.border_rect.setBrush(QBrush(QColor(theme_cfg.get("scene_bg", "#161216"))))
        if hasattr(self, 'view') and self.view:
            self.view.viewport().update()
        
        cur_lang = APP_CONFIG.get("language", "ru")
        theme_names = ALL_LANGUAGES.get(cur_lang, {}).get("theme_names", {})
        display_name = theme_names.get(theme_code, theme_code.capitalize())
        self.setWindowTitle(f"{tr('app_title')} — {display_name} | PIN: {APP_CONFIG['pin']}")

        for card in self.added_widgets:
            card.update_theme_style(theme_code, cur_lang)

    def retranslate_ui(self):
        cur_lang = APP_CONFIG.get("language", "ru")
        cur_theme = APP_CONFIG.get("theme", "cult")
        theme_names = ALL_LANGUAGES.get(cur_lang, {}).get("theme_names", {})
        display_name = theme_names.get(cur_theme, cur_theme.capitalize())
        self.setWindowTitle(f"{tr('app_title')} — {display_name} | PIN: {APP_CONFIG['pin']}")

        self.brand_lbl.setText(tr("app_title"))
        nav_texts = [
            "🕯  " + tr("tab_altar"),
            "🔔  " + tr("tab_omens"),
            "⚙  " + tr("tab_settings"),
        ]
        for i, txt in enumerate(nav_texts):
            if i < len(self.nav_btns):
                self.nav_btns[i].setText(txt)
        cur_idx = self.tabs.currentIndex()
        titles = [tr("tab_altar"), tr("tab_omens"), tr("tab_settings")]
        if 0 <= cur_idx < len(titles):
            self.section_title.setText(titles[cur_idx])

        self.ip_btn.setToolTip(tr("copy_tooltip"))
        self.btn_qr.setToolTip(tr("qr_tooltip"))
        self.btn_about.setText("♡ " + tr("btn_about"))
        self.btn_github.setText("↗ " + tr("btn_github"))
        self.btn_deploy.setText("🔥  " + tr("btn_deploy"))
        self.update_quick_lang_buttons()
        self.update_ui_mode_button()

        self.btn_save.setText("💾 " + tr("btn_save_preset"))
        self.btn_load.setText("📂 " + tr("btn_load_preset"))
        self.btn_del_sel.setText("🗑 " + tr("btn_del_selected"))
        self.btn_clear.setText("✕ " + tr("btn_clear_canvas"))
        self.lbl_add_widgets.setText(tr("lbl_add_widgets"))
        self.btn_clock.setText(tr("w_clock"))
        self.btn_cpu.setText(tr("w_cpu"))
        self.btn_ram.setText(tr("w_ram"))
        self.btn_disk.setText(tr("w_disk"))
        self.btn_uptime.setText(tr("w_uptime"))
        self.btn_battery.setText(tr("w_battery"))
        self.btn_temp.setText(tr("w_temp"))
        self.btn_network.setText(tr("w_network"))
        self.btn_spotify.setText(tr("w_spotify"))
        self.btn_volume.setText(tr("w_volume"))
        self.btn_app.setText(tr("w_launcher"))
        self.btn_img.setText(tr("w_image"))
        self.btn_omen.setText(tr("w_omen"))
        self.lbl_page.setText(tr("lbl_page"))
        self.update_clients_badge()

        self.omens_info_lbl.setText(tr("omens_info"))
        self.omens_group_hdr.setText(tr("omens_group"))
        self.chk_tg.setText(tr("omen_tg"))
        self.chk_dc.setText(tr("omen_dc"))
        self.chk_st.setText(tr("omen_st"))
        self.btn_test_tg.setText(tr("btn_test_omen"))
        self.btn_test_dc.setText(tr("btn_test_omen"))
        self.btn_test_st.setText(tr("btn_test_omen"))

        self.hdr_appearance.setText(tr("sec_appearance"))
        self.lbl_ui_mode.setText(tr("sec_ui_mode") + ":")
        self.refresh_ui_mode_combo()
        self.lbl_lang.setText(tr("sec_lang") + ":")
        self.lbl_theme.setText(tr("sec_theme") + ":")
        self.refresh_theme_combo()
        self.lbl_font.setText(tr("sec_font") + ":")
        self.refresh_font_combo()

        self.hdr_canvas.setText(tr("sec_canvas"))
        self.lbl_preset.setText(tr("lbl_profile"))
        self.refresh_presets_combo()
        self.lbl_orient.setText(tr("lbl_orientation"))
        self.btn_orient_h.setText(tr("orient_h"))
        self.btn_orient_v.setText(tr("orient_v"))
        self.lbl_w.setText(tr("lbl_width"))
        self.lbl_h.setText(tr("lbl_height"))
        self.btn_apply_res.setText(tr("btn_apply_res"))
        self.lbl_dimmer.setText(tr("lbl_dimmer"))
        self.refresh_dimmer_combo()
        self.chk_oled_shift.setText(tr("chk_oled_shift"))
        self.chk_oled_black.setText(tr("chk_oled_black"))

        self.hdr_net.setText(tr("sec_net"))
        self.lbl_adapter.setText(tr("lbl_adapter"))
        self.btn_refresh_ips.setText(tr("btn_refresh"))
        self.btn_refresh_ips.setToolTip(tr("refresh_ip_tooltip"))
        self.lbl_ip_hint.setText(tr("lbl_adapter_hint"))
        self.refresh_ip_combo()
        self.settings_pin_lbl.setText(f"{tr('pin_current')}  {APP_CONFIG['pin']}")
        self.btn_regen_pin.setText(tr("btn_regen_pin"))

        self.hdr_system.setText(tr("sec_system"))
        self.ag_lbl.setText(tr("autostart_linux_lbl") if IS_LINUX else tr("autostart_lbl"))
        self.refresh_autostart_button()
        self.lbl_steam_hint.setText(tr("steam_lbl"))
        self.btn_steam.setText(tr("btn_add_to_steam"))

        for card in self.added_widgets:
            card.update_theme_style(cur_theme, cur_lang)

        if self.app_manager:
            self.app_manager.update_tray_texts()

    def refresh_ip_combo(self):
        self.combo_ip.blockSignals(True)
        self.combo_ip.clear()
        adapters = get_network_adapters()
        selected_ip = APP_CONFIG.get("selected_ip")
        
        idx_to_select = 0
        for i, a in enumerate(adapters):
            label = f"{a['name']} ({a['ip']})"
            if a['is_primary'] and not a['is_virtual']:
                label += f" [{tr('ip_primary')}]"
            elif a['is_virtual']:
                label += f" [{tr('ip_virtual')}]"
            self.combo_ip.addItem(label, a['ip'])
            if selected_ip and a['ip'] == selected_ip:
                idx_to_select = i
            elif not selected_ip and a['is_primary'] and not a['is_virtual']:
                idx_to_select = i

        if self.combo_ip.count() > 0:
            self.combo_ip.setCurrentIndex(idx_to_select)
        self.combo_ip.blockSignals(False)

    def on_ip_selected(self):
        chosen_ip = self.combo_ip.currentData()
        if chosen_ip:
            APP_CONFIG["selected_ip"] = chosen_ip
            save_config(APP_CONFIG)
            self.current_ip = chosen_ip
            self.update_ip_button()
            if self.app_manager:
                self.app_manager.update_tray_tooltip()
                self.app_manager.update_tray_info_action()

    def update_ip_button(self):
        if hasattr(self, 'ip_btn'):
            self.ip_btn.setText(f"{self.current_ip}:8888")

    def copy_ip_link(self):
        url = f"http://{self.current_ip}:8888"
        QApplication.clipboard().setText(url)
        self.ip_btn.setText(tr("btn_copied"))
        QTimer.singleShot(1500, self.update_ip_button)

    def show_qr_dialog(self):
        dlg = QRCodeDialog(self, self.current_ip, APP_CONFIG["pin"])
        dlg.exec()

    def closeEvent(self, event):
        if self.app_manager and self.app_manager.has_tray() and not getattr(self.app_manager, 'is_exiting', False):
            event.ignore()
            self.app_manager.minimize_editor()
        else:
            event.accept()

    def save_preset_silent(self):
        data = self.build_layout_list()
        try:
            with open(PRESET_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка фонового сохранения пресета: {e}")

    def cleanup_for_tray(self):
        if hasattr(self, 'clients_timer') and self.clients_timer:
            self.clients_timer.stop()
        for card in self.added_widgets:
            if card.movie:
                try:
                    card.movie.stop()
                    card.movie.deleteLater()
                except Exception:
                    pass
                card.movie = None
        self.scene.clear()
        self.added_widgets.clear()

    def update_orientation_buttons(self, is_horizontal):
        self.btn_orient_h.setChecked(is_horizontal)
        self.btn_orient_v.setChecked(not is_horizontal)
        self.btn_orient_h.setProperty("activeToggle", is_horizontal)
        self.btn_orient_v.setProperty("activeToggle", not is_horizontal)
        self.repolish(self.btn_orient_h)
        self.repolish(self.btn_orient_v)

    def set_orientation(self, horizontal=True):
        w = self.spin_w.value()
        h = self.spin_h.value()
        if horizontal and w < h:
            self.spin_w.setValue(h)
            self.spin_h.setValue(w)
        elif not horizontal and w > h:
            self.spin_w.setValue(h)
            self.spin_h.setValue(w)
        self.update_orientation_buttons(horizontal)
        self.apply_screen_size(silent=True)

    def on_preset_selected(self):
        dims = self.combo_presets.currentData()
        if dims:
            w, h = dims[0], dims[1]
            if self.btn_orient_v.isChecked() and w > h:
                w, h = h, w
            self.spin_w.setValue(w)
            self.spin_h.setValue(h)

    def apply_screen_size(self, silent=False):
        new_w = self.spin_w.value()
        new_h = self.spin_h.value()

        self.update_orientation_buttons(new_w >= new_h)
        APP_CONFIG["screen_w"] = new_w
        APP_CONFIG["screen_h"] = new_h
        save_config(APP_CONFIG)

        self.scene.setSceneRect(0, 0, new_w, new_h)
        self.border_rect.setRect(0, 0, new_w, new_h)
        self.res_badge.setText(f"📐 {new_w}×{new_h}")
        if hasattr(self, 'view') and self.view:
            self.view.fit_canvas()

        all_items = list(self.added_widgets)
        if self.notify_anchor:
            all_items.append(self.notify_anchor)
        for item in all_items:
            clamped_x = max(0.0, min(item.x(), float(max(0, new_w - item.card_w))))
            clamped_y = max(0.0, min(item.y(), float(max(0, new_h - item.card_h))))
            item.setPos(clamped_x, clamped_y)

        if not silent:
            QMessageBox.information(self, tr("canvas_updated_title"), tr("canvas_updated_text", w=new_w, h=new_h))

    def refresh_autostart_button(self):
        if is_autostart_enabled():
            txt = tr("autostart_linux_on") if IS_LINUX else tr("autostart_on")
            self.btn_autostart.setText(txt)
            self.btn_autostart.setProperty("okBtn", True)
            self.btn_autostart.setProperty("accentBtn", False)
        else:
            txt = tr("autostart_linux_off") if IS_LINUX else tr("autostart_off")
            self.btn_autostart.setText(txt)
            self.btn_autostart.setProperty("okBtn", False)
            self.btn_autostart.setProperty("accentBtn", True)
        self.repolish(self.btn_autostart)

    def toggle_autostart(self):
        currently_on = is_autostart_enabled()
        success = set_autostart(not currently_on)
        title = tr("sec_autostart_linux") if IS_LINUX else tr("sec_autostart")
        if success:
            self.refresh_autostart_button()
            if IS_LINUX:
                msg = tr("autostart_linux_off") if currently_on else tr("autostart_linux_on")
            else:
                msg = tr("autostart_off") if currently_on else tr("autostart_on")
            QMessageBox.information(self, title, msg)
        else:
            err = "Не удалось изменить параметры службы systemd." if IS_LINUX else "Не удалось изменить параметры реестра Windows."
            QMessageBox.warning(self, title, err)

    def on_add_to_steam_clicked(self):
        ok, res = add_to_steam_gaming_mode()
        if ok:
            QMessageBox.information(self, tr("steam_added_title"), tr("steam_added_text"))
        else:
            if res == "steam_not_found":
                QMessageBox.warning(self, tr("steam_not_found_title"), tr("steam_not_found_text"))
            else:
                QMessageBox.warning(self, tr("steam_not_found_title"), f"Ошибка сохранения shortcuts.vdf: {res}")

    def regenerate_pin(self):
        new_pin = str(random.randint(1000, 9999))
        APP_CONFIG["pin"] = new_pin
        save_config(APP_CONFIG)
        self.pin_label.setText(f"🔑 PIN: {new_pin}")
        self.settings_pin_lbl.setText(f"{tr('pin_current')} {new_pin}")
        cur_t = APP_CONFIG.get("theme", "cult")
        cur_l = APP_CONFIG.get("language", "ru")
        display_name = ALL_LANGUAGES.get(cur_l, {}).get("theme_names", {}).get(cur_t, cur_t.capitalize())
        self.setWindowTitle(f"{tr('app_title')} — {display_name} | PIN: {new_pin}")
        if self.app_manager:
            self.app_manager.update_tray_tooltip()
            self.app_manager.update_tray_info_action()
        QMessageBox.information(self, tr("btn_regen_pin"), f"{tr('pin_current')} {new_pin}")

    def add_widget(self, w_type, title, default_text, color, width, height,
                   x=40, y=40, app_id=None, app_path=None, media_file=None, page=None,
                   custom_title=None, custom_color=None, custom_bg=None,
                   show_seconds=True, show_date=False):
        target_page = self.current_page if page is None else int(page)
        card = CultWidgetCard(
            w_type, title, default_text, color, width, height,
            app_id, app_path, media_file, page=target_page,
            custom_title=custom_title, custom_color=custom_color, custom_bg=custom_bg,
            show_seconds=show_seconds, show_date=show_date
        )
        card.setPos(x, y)
        card.setVisible(target_page == self.current_page)
        self.scene.addItem(card)
        self.added_widgets.append(card)

    def add_launcher_widget(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, tr("w_launcher"), "", "Все файлы (*.*)"
        )
        if not file_path:
            return
            
        default_name = os.path.splitext(os.path.basename(file_path))[0]
        label, ok = QInputDialog.getText(
            self, tr("launcher_dialog_title"), tr("launcher_dialog_text"), text=default_name
        )
        if not ok or not label.strip():
            return

        self.push_undo_snapshot()
        app_id = f"app_{random.randint(10000, 99999)}"
        registered_apps[app_id] = file_path

        cur_t = APP_CONFIG.get("theme", "cult")
        accent = THEMES.get(cur_t, THEMES["cult"]).get("accents", {}).get("launcher", "#e6b800")
        title = get_theme_title("launcher")
        sw, sh = self.scaled_widget_size(190, 70)
        self.add_widget(
            "launcher", title, label.strip(), accent, 
            width=sw, height=sh, app_id=app_id, app_path=file_path, page=self.current_page
        )

    def add_image_widget(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, tr("w_image"), "", tr("image_dialog_filter")
        )
        if not file_path:
            return

        ext = os.path.splitext(file_path)[1].lower()
        new_filename = f"art_{random.randint(10000, 99999)}{ext}"
        dest_path = os.path.join(MEDIA_DIR, new_filename)
        try:
            shutil.copy2(file_path, dest_path)
        except Exception as e:
            QMessageBox.warning(self, tr("w_image"), tr("image_copy_error", err=str(e)))
            return

        self.push_undo_snapshot()
        cur_t = APP_CONFIG.get("theme", "cult")
        accent = THEMES.get(cur_t, THEMES["cult"]).get("accents", {}).get("launcher", "#8a1c1c")
        sw, sh = self.scaled_widget_size(140, 140)
        self.add_widget(
            "image", "ИКОНА", "", accent,
            width=sw, height=sh, media_file=new_filename, page=self.current_page
        )

    def clear_canvas(self, record_undo=True):
        if record_undo and self.added_widgets:
            self.push_undo_snapshot()
        for card in self.added_widgets:
            if card.movie:
                try:
                    card.movie.stop()
                    card.movie.deleteLater()
                except Exception:
                    pass
                card.movie = None
            self.scene.removeItem(card)
        self.added_widgets.clear()
        registered_apps.clear()
        self.scene.clear_guides()

    def build_layout_list(self):
        layout_data = []
        for card in self.added_widgets:
            if card.w_type == "notify_anchor":
                side = min(card.card_w, card.card_h)
                layout_data.append({
                    "type": "notify_anchor",
                    "w": side,
                    "h": side,
                    "x": int(card.x()),
                    "y": int(card.y()),
                    "page": getattr(card, "page", 0)
                })
                continue
            item_info = {
                "type": card.w_type,
                "title": card.card_title,
                "label": card.label_text,
                "color": card.accent_color,
                "w": card.card_w,
                "h": card.card_h,
                "x": int(card.x()),
                "y": int(card.y()),
                "page": getattr(card, "page", 0)
            }
            if card.custom_title:
                item_info["custom_title"] = card.custom_title
            if card.custom_color:
                item_info["custom_color"] = card.custom_color
            if card.custom_bg:
                item_info["custom_bg"] = card.custom_bg
            if card.w_type == "clock":
                item_info["show_seconds"] = bool(card.show_seconds)
                item_info["show_date"] = bool(card.show_date)
            if card.w_type == "launcher":
                item_info["id"] = card.app_id
                item_info["path"] = card.app_path
            elif card.w_type == "image":
                item_info["file"] = card.media_file
            layout_data.append(item_info)
        return layout_data

    def make_layout_packet(self, layout_data):
        current_theme = APP_CONFIG.get("theme", "cult")
        current_lang = APP_CONFIG.get("language", "ru")
        lang_dict = ALL_LANGUAGES.get(current_lang, ALL_LANGUAGES.get("ru", {}))
        return json.dumps({
            "action": "update_layout",
            "screen_w": APP_CONFIG["screen_w"],
            "screen_h": APP_CONFIG["screen_h"],
            "theme": current_theme,
            "font": APP_CONFIG.get("font", "auto"),
            "dimmer": APP_CONFIG.get("dimmer", 100),
            "oled_shift": bool(APP_CONFIG.get("oled_shift", False)),
            "oled_black": bool(APP_CONFIG.get("oled_black", False)),
            "theme_titles": lang_dict.get("theme_titles", {}).get(current_theme, {}),
            "widgets": layout_data
        }, ensure_ascii=False)

    def save_preset(self):
        data = self.build_layout_list()
        try:
            with open(PRESET_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            QMessageBox.information(self, tr("preset_saved_title"), tr("preset_saved_text", file=PRESET_FILE))
        except Exception as e:
            QMessageBox.warning(self, tr("app_title"), f"Не удалось сохранить: {e}")

    def load_preset(self, silent=False):
        if not os.path.exists(PRESET_FILE):
            if not silent:
                QMessageBox.warning(self, tr("preset_empty_title"), tr("preset_empty_text"))
            return
        try:
            with open(PRESET_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.clear_canvas(record_undo=False)
            anchor_found = False

            cur_t = APP_CONFIG.get("theme", "cult")
            cur_l = APP_CONFIG.get("language", "ru")

            for item in data:
                if item["type"] == "notify_anchor":
                    item_page = int(item.get("page", 0))
                    self.ensure_notify_anchor(item["x"], item["y"], item["w"], item["h"], page=item_page)
                    anchor_found = True
                    continue

                app_id = item.get("id")
                app_path = item.get("path")
                media_file = item.get("file")
                if item["type"] == "launcher" and app_id and app_path:
                    registered_apps[app_id] = app_path

                card_title = get_theme_title(item["type"], cur_t, cur_l) if item["type"] != "image" else item["title"]
                item_page = int(item.get("page", 0))
                self.add_widget(
                    item["type"], card_title, item["label"], item["color"],
                    item["w"], item["h"], item["x"], item["y"], app_id, app_path, media_file, page=item_page,
                    custom_title=item.get("custom_title"),
                    custom_color=item.get("custom_color"),
                    custom_bg=item.get("custom_bg"),
                    show_seconds=item.get("show_seconds", True),
                    show_date=item.get("show_date", False)
                )

            if not anchor_found:
                self.ensure_notify_anchor()

            global current_layout_json
            current_layout_json = self.make_layout_packet(data)
            if not silent:
                QMessageBox.information(self, tr("preset_loaded_title"), tr("preset_loaded_text"))
        except Exception as e:
            if not silent:
                QMessageBox.warning(self, tr("app_title"), f"Сбой загрузки: {e}")

    def deploy_to_phone(self):
        global current_layout_json
        layout_data = self.build_layout_list()
        self.save_preset_silent()
        current_layout_json = self.make_layout_packet(layout_data)
        
        if ws_loop and ws_loop.is_running():
            asyncio.run_coroutine_threadsafe(broadcast_message(current_layout_json), ws_loop)
            QMessageBox.information(self, tr("ritual_complete_title"), tr("ritual_complete_text"))
        else:
            QMessageBox.warning(self, tr("app_title"), tr("server_not_running"))

    def show_about_dialog(self):
        dlg = AboutDialog(self)
        dlg.exec()

# --- СИСТЕМНЫЙ ТРЕЙ И УПРАВЛЕНИЕ ЖИЗНЕННЫМ ЦИКЛОМ (RAM ОПТИМИЗАЦИЯ) ---
class AppManager:
    def __init__(self, q_app):
        self.app = q_app
        self.editor = None
        self.tray_icon = None
        self.info_action = None
        self.action_qr = None
        self.action_open = None
        self.action_exit = None
        self.has_shown_tray_bubble = False
        self.is_exiting = False
        self.init_tray()

    def has_tray(self):
        return self.tray_icon is not None and self.tray_icon.isVisible()

    def init_tray(self):
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return

        icon_path = get_resource_path("cult_altar.ico")
        icon = QIcon(icon_path) if os.path.exists(icon_path) else QIcon()

        self.tray_icon = QSystemTrayIcon(icon, self.app)
        self.update_tray_tooltip()

        self.tray_menu = QMenu()
        self.apply_tray_theme()

        self.info_action = QAction("", self.tray_menu)
        self.info_action.setEnabled(False)
        self.tray_menu.addAction(self.info_action)
        self.update_tray_info_action()

        self.action_qr = QAction(tr("tray_qr"), self.tray_menu)
        self.action_qr.triggered.connect(self.show_qr_from_tray)
        self.tray_menu.addAction(self.action_qr)

        self.tray_menu.addSeparator()

        self.action_open = QAction(tr("tray_open"), self.tray_menu)
        self.action_open.triggered.connect(self.show_editor)
        self.tray_menu.addAction(self.action_open)

        self.tray_menu.addSeparator()

        self.action_exit = QAction(tr("tray_close"), self.tray_menu)
        self.action_exit.triggered.connect(self.exit_app)
        self.tray_menu.addAction(self.action_exit)

        self.tray_icon.setContextMenu(self.tray_menu)
        self.tray_icon.activated.connect(self.on_tray_activated)
        self.tray_icon.show()

    def apply_tray_theme(self):
        if not hasattr(self, 'tray_menu') or not self.tray_menu:
            return
        if APP_CONFIG.get("ui_mode", "dark") == "light":
            self.tray_menu.setStyleSheet("""
                QMenu { background-color: #e4e7ed; color: #181c24; border: 1px solid #b8becb; font-family: "Segoe UI", sans-serif; border-radius: 6px; padding: 4px; }
                QMenu::item { padding: 6px 20px 6px 12px; border-radius: 4px; }
                QMenu::item:selected { background-color: #efe0d4; color: #9a3412; }
                QMenu::item:disabled { color: #64748b; }
                QMenu::separator { height: 1px; background-color: #c8cdd8; margin: 4px 6px; }
            """)
        else:
            self.tray_menu.setStyleSheet("""
                QMenu { background-color: #151822; color: #edf0f7; border: 1px solid #262c3f; font-family: "Segoe UI", sans-serif; border-radius: 6px; padding: 4px; }
                QMenu::item { padding: 6px 20px 6px 12px; border-radius: 4px; }
                QMenu::item:selected { background-color: #2c221b; color: #fb923c; }
                QMenu::item:disabled { color: #64748b; }
                QMenu::separator { height: 1px; background-color: #23283a; margin: 4px 6px; }
            """)

    def update_tray_texts(self):
        self.apply_tray_theme()
        if self.action_qr:
            self.action_qr.setText(tr("tray_qr"))
        if self.action_open:
            self.action_open.setText(tr("tray_open"))
        if self.action_exit:
            self.action_exit.setText(tr("tray_close"))
        self.update_tray_tooltip()
        self.update_tray_info_action()

    def update_tray_info_action(self):
        if self.info_action:
            ip = get_current_ip()
            pin = APP_CONFIG.get("pin", "")
            self.info_action.setText(f"🌐 {ip}:8888 | PIN: {pin}")

    def update_tray_tooltip(self):
        if self.tray_icon:
            ip = get_current_ip()
            pin = APP_CONFIG.get("pin", "")
            self.tray_icon.setToolTip(f"{tr('app_title')}\nhttp://{ip}:8888 | PIN: {pin}")

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:  # Левый клик по иконке трея
            if self.editor and self.editor.isVisible():
                self.minimize_editor()
            else:
                self.show_editor()

    def show_editor(self):
        self.update_tray_info_action()
        self.update_tray_tooltip()
        if self.editor is None:
            self.editor = DashboardEditor(self)
        self.editor.show()
        self.editor.raise_()
        self.editor.activateWindow()

    def minimize_editor(self):
        if self.editor:
            self.editor.save_preset_silent()
            self.editor.cleanup_for_tray()
            self.editor.deleteLater()
            self.editor = None
            gc.collect()

        if self.tray_icon and not self.has_shown_tray_bubble:
            self.tray_icon.showMessage(
                tr("tray_bubble_title"),
                tr("tray_bubble_text"),
                QSystemTrayIcon.MessageIcon.Information,
                3000
            )
            self.has_shown_tray_bubble = True

    def show_qr_from_tray(self):
        ip = get_current_ip()
        pin = APP_CONFIG.get("pin", "")
        dlg = QRCodeDialog(None, ip, pin)
        dlg.exec()

    def exit_app(self):
        self.is_exiting = True
        if self.editor:
            self.editor.save_preset_silent()
            self.editor.cleanup_for_tray()
            self.editor.close()
            self.editor = None
        if self.tray_icon:
            self.tray_icon.hide()
        self.app.quit()

if __name__ == '__main__':
    # Поддержка фонового запуска без GUI (для systemd / Steam Deck Gaming Mode)
    if "--headless" in sys.argv or "--server-only" in sys.argv:
        print("🕯️ Запуск Cult Altar Dashboard в фоновом режиме (Headless Server)...")
        threading.Thread(target=start_http_server, daemon=True).start()
        start_ws_server()
        sys.exit(0)

    threading.Thread(target=start_http_server, daemon=True).start()
    threading.Thread(target=start_ws_server, daemon=True).start()
    
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setQuitOnLastWindowClosed(False)
    
    app_manager = AppManager(app)
    app_manager.show_editor()
    
    sys.exit(app.exec())