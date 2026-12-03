"""Графический интерфейс (tkinter) по макетам отчёта: вход, мониторинг, профили, рекомендации, отчётность, завершение смены."""
import tkinter as tk
from tkinter import messagebox, ttk

from .algorithms import ФабрикаАлгоритмов
from .models import НормаБрака
from .system import СистемаКонтроляКачества
from .ui_state import МашинаСостоянийИнтерфейса
from .users import (АдминистративнаяСтруктура, ИнженерПоКачеству, ОператорЛинии, ОшибкаАвторизации,
                    СервисАвторизации)

ВКЛАДКИ = [("Мониторинг", "UI_Мониторинг"), ("Профили и оборудование", "UI_НастройкаПрофиля"),
           ("Рекомендации", "UI_Рекомендации"), ("Отчётность", "UI_Отчётность")]
ОБОРУДОВАНИЕ = ["Камера №1 (основная)", "Камера №2 (боковая)", "Лазерный датчик геометрии"]

# Цветовая палитра (по макетам отчёта)
BG_WINDOW = "#f1f5f9"
BG_CARD = "#ffffff"
BORDER_CARD = "#e2e8f0"
TEXT_PRIMARY = "#0f172a"
TEXT_SECONDARY = "#64748b"
ACCENT_BLUE = "#2563eb"
ACCENT_BLUE_HOVER = "#1d4ed8"
ACCENT_GREEN = "#16a34a"
ACCENT_GREEN_HOVER = "#15803d"
ACCENT_RED = "#dc2626"
ACCENT_RED_HOVER = "#b91c1c"
BG_ACTIVE_TAB = "#eff6ff"
BG_CANVAS = "#1e293b"
BG_CURRENT_SETTINGS = "#f8fafc"
BG_RECOMMENDED = "#f0fdf4"
BG_RED_SOFT = "#fef2f2"
BG_GREEN_SOFT = "#dcfce7"
TEXT_GREEN = "#15803d"
TEXT_RED = "#b91c1c"


class Приложение(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("АСККП — автоматизированный контроль качества")
        self.geometry("1160x740")
        self.minsize(1020, 660)
        self.configure(bg=BG_WINDOW)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=BG_CARD, background=BG_CARD,
                        foreground=TEXT_PRIMARY, bordercolor=BORDER_CARD, padding=6)
        style.map("TCombobox", fieldbackground=[("readonly", BG_CARD)],
                  foreground=[("readonly", TEXT_PRIMARY)])

        self.система = СистемаКонтроляКачества()
        self.авторизация = СервисАвторизации(self.система)
        self.пользователь = None
        self.смена = None
        self.машина = МашинаСостоянийИнтерфейса(self._при_входе)
        self.машина.обработать("компоненты загружены")
        self.after(700, self._тик)

    # ---- вспомогательные виджеты (корректно рендерятся на macOS) ----
    def _при_входе(self, имя, _описание):
        for в in self.winfo_children():
            в.destroy()
        {"UI_Авторизация": self._экран_входа, "UI_Ошибка": self._экран_ошибки, "UI_Мониторинг": self._мониторинг,
         "UI_НастройкаПрофиля": self._профили, "UI_Рекомендации": self._рекомендации,
         "UI_Отчётность": self._отчётность, "UI_Выход": self._выход, "UI_ДетальПроблемы": self._детали}.get(имя, lambda: None)()

    def _создать_карточку(self, родитель, **pack_kwargs):
        ф = tk.Frame(родитель, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1)
        ф.pack(**pack_kwargs)
        return ф

    def _бейдж(self, родитель, текст, bg, fg=BG_CARD, font_size=9, **pack_kwargs):
        л = tk.Label(родитель, text=текст, bg=bg, fg=fg, font=("", font_size, "bold"), padx=9, pady=3)
        л.pack(**pack_kwargs)
        return л

    def _кнопка(self, родитель, текст, command, bg=ACCENT_BLUE, fg=BG_CARD,
                hover_bg=None, border=None, font=("", 10, "bold"), padx=16, pady=8, **pack_kwargs):
        """Кнопка на базе tk.Label — корректно отображает цвета и рамки на macOS."""
        hover = hover_bg or bg
        if border:
            обёртка = tk.Frame(родитель, bg=border, padx=1, pady=1)
            л = tk.Label(обёртка, text=текст, bg=bg, fg=fg, font=font, padx=padx, pady=pady, cursor="hand2")
            л.pack(fill="both", expand=True)
            виджет = обёртка
        else:
            л = tk.Label(родитель, text=текст, bg=bg, fg=fg, font=font, padx=padx, pady=pady, cursor="hand2")
            виджет = л

        def _клик(_e):
            if command:
                command()

        л.bind("<Button-1>", _клик)
        л.bind("<Enter>", lambda _e: л.config(bg=hover))
        л.bind("<Leave>", lambda _e: л.config(bg=bg))
        if pack_kwargs:
            виджет.pack(**pack_kwargs)
        return л

    def _поле_ввода(self, родитель, перем, show="", width=34, font=("", 11)):
        обёртка = tk.Frame(родитель, bg=BG_CARD, highlightbackground=BORDER_CARD,
                           highlightcolor=ACCENT_BLUE, highlightthickness=1)
        e = tk.Entry(обёртка, textvariable=перем, show=show, width=width, font=font,
                     bg=BG_CARD, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY,
                     relief="flat", bd=6)
        e.pack(fill="x", expand=True)
        return обёртка, e

    def _шапка(self):
        х = tk.Frame(self, bg=BG_CARD, height=62)
        х.pack(fill="x", side="top")
        х.pack_propagate(False)
        tk.Frame(self, bg=BORDER_CARD, height=1).pack(fill="x", side="top")

        # Левая часть
        лев = tk.Frame(х, bg=BG_CARD)
        лев.pack(side="left", padx=20)
        self._бейдж(лев, "A", ACCENT_BLUE, BG_CARD, font_size=11, side="left")
        tk.Label(лев, text="АСККП", bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 15, "bold")).pack(side="left", padx=(8, 12))
        статус_линии = "Линия №1 активна" if self.система.конвейер.работает else "Линия №1 остановлена"
        цвет_фона = BG_GREEN_SOFT if self.система.конвейер.работает else BG_RED_SOFT
        цвет_текста = TEXT_GREEN if self.система.конвейер.работает else TEXT_RED
        self._бейдж(лев, статус_линии, цвет_фона, цвет_текста, font_size=9, side="left")

        # Центральные вкладки (плоские, без рамок)
        центр = tk.Frame(х, bg=BG_CARD)
        центр.pack(side="left", padx=28)
        for текст, сост in ВКЛАДКИ:
            активна = (self.машина.текущее == сост)
            self._кнопка(
                центр, текст, lambda с=сост: self._перейти(с),
                bg=BG_ACTIVE_TAB if активна else BG_CARD,
                fg=ACCENT_BLUE if активна else TEXT_SECONDARY,
                hover_bg=BG_ACTIVE_TAB,
                font=("", 10, "bold" if активна else "normal"),
                padx=14, pady=8, side="left", padx_outer=2
            ) if False else None
            кн = self._кнопка(
                центр, текст, lambda с=сост: self._перейти(с),
                bg=BG_ACTIVE_TAB if активна else BG_CARD,
                fg=ACCENT_BLUE if активна else TEXT_SECONDARY,
                hover_bg=BG_ACTIVE_TAB,
                font=("", 10, "bold" if активна else "normal"),
                padx=14, pady=7
            )
            кн.pack(side="left", padx=3)

        # Правая часть
        прав = tk.Frame(х, bg=BG_CARD)
        прав.pack(side="right", padx=20)
        self._кнопка(
            прав, "Завершить смену", lambda: self.машина.обработать("выход"),
            bg=BG_CARD, fg=TEXT_PRIMARY, hover_bg=BG_RED_SOFT, border=BORDER_CARD,
            font=("", 10), padx=12, pady=5, side="right"
        )
        роль = {ОператорЛинии: "Оператор", ИнженерПоКачеству: "Инженер", АдминистративнаяСтруктура: "Администратор"}.get(
            type(self.пользователь), type(self.пользователь).__name__)
        tk.Label(прав, text=f"{роль}: {self.пользователь.фио}", bg=BG_CARD, fg=TEXT_SECONDARY,
                 font=("", 10)).pack(side="right", padx=(0, 14))

    def _перейти(self, сост):
        тек = self.машина.текущее
        карта = {
            "UI_Мониторинг": {"UI_НастройкаПрофиля": "Профили и нормы", "UI_Рекомендации": "Рекомендации ИИ", "UI_Отчётность": "Отчётность и аналитика"},
            "UI_НастройкаПрофиля": {"UI_Мониторинг": "возврат", "UI_Рекомендации": "запросить рекомендации"},
            "UI_Рекомендации": {"UI_Мониторинг": "возврат к мониторингу", "UI_НастройкаПрофиля": "возврат"},
            "UI_Отчётность": {"UI_Мониторинг": "возврат"},
            "UI_ДетальПроблемы": {"UI_Мониторинг": "закрытие модального окна"},
        }
        if тек == сост:
            return
        if сост in карта.get(тек, {}):
            self.машина.обработать(карта[тек][сост])
        else:
            self._перейти("UI_Мониторинг")
            self._перейти(сост)

    def _доступ(self, класс, действие):
        if not isinstance(self.пользователь, класс):
            messagebox.showwarning("Нет доступа", "Действие недоступно для вашей роли")
            return
        try:
            действие()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    # ---- экраны ----
    def _экран_входа(self):
        контейнер = tk.Frame(self, bg=BG_WINDOW)
        контейнер.pack(expand=True, fill="both")

        карточка = tk.Frame(контейнер, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=40, pady=36)
        карточка.place(relx=0.5, rely=0.5, anchor="center")

        верх = tk.Frame(карточка, bg=BG_CARD)
        верх.pack(anchor="w", pady=(0, 10))
        self._бейдж(верх, "A", ACCENT_BLUE, BG_CARD, font_size=12, side="left")

        tk.Label(карточка, text="Вход в систему", bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 20, "bold")).pack(anchor="w", pady=(0, 4))
        tk.Label(карточка, text="Автоматизированный контроль качества", bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 11)).pack(anchor="w", pady=(0, 20))

        self.лог = tk.StringVar(value="10492")
        self.пар = tk.StringVar(value="operator1")

        for подпись, перем, звезда in (("Табельный номер или логин", self.лог, ""), ("Пароль", self.пар, "•")):
            tk.Label(карточка, text=подпись, bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 10)).pack(anchor="w", pady=(8, 4))
            об, _ = self._поле_ввода(карточка, перем, show=звезда, width=36)
            об.pack(fill="x")

        tk.Label(карточка, text="Производственный участок", bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 10)).pack(anchor="w", pady=(12, 4))
        self.участок = ttk.Combobox(карточка, values=["Линия №1 — Корпусные детали"], state="readonly", width=34, font=("", 11))
        self.участок.pack(fill="x")
        self.участок.current(0)

        tk.Label(карточка, text="Демо: 10492/operator1, 20001/engineer1, 30001/admin1",
                 bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 9)).pack(anchor="w", pady=(14, 20))

        self._кнопка(
            карточка, "Войти в систему", self._войти,
            bg=ACCENT_BLUE, fg=BG_CARD, hover_bg=ACCENT_BLUE_HOVER,
            font=("", 11, "bold"), padx=24, pady=11, fill="x"
        )

    def _войти(self):
        try:
            self.пользователь = self.авторизация.войти(self.лог.get(), self.пар.get())
            if isinstance(self.пользователь, ОператорЛинии):
                self.смена = self.пользователь.зафиксировать_начало_смены()
            else:
                self.система.контроллер_сбора.запустить_опрос()
            self.машина.обработать("успех входа")
        except ОшибкаАвторизации as e:
            self.ошибка = str(e)
            self.машина.обработать("ошибка входа")

    def _экран_ошибки(self):
        ф = tk.Frame(self, bg=BG_WINDOW)
        ф.pack(expand=True, fill="both")
        карточка = tk.Frame(ф, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=40, pady=36)
        карточка.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(карточка, text="Ошибка входа", bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 16, "bold")).pack(pady=(0, 8))
        tk.Label(карточка, text=self.ошибка, bg=BG_CARD, fg=ACCENT_RED, font=("", 11), wraplength=340).pack(pady=(0, 22))
        кн = tk.Frame(карточка, bg=BG_CARD)
        кн.pack()
        self._кнопка(кн, "Повторить", lambda: self.машина.обработать("повтор"),
                     bg=ACCENT_BLUE, fg=BG_CARD, hover_bg=ACCENT_BLUE_HOVER, padx=20, pady=8, side="left", padx_pad=None) if False else None
        self._кнопка(кн, "Повторить", lambda: self.машина.обработать("повтор"),
                     bg=ACCENT_BLUE, fg=BG_CARD, hover_bg=ACCENT_BLUE_HOVER, padx=20, pady=8, side="left")
        tk.Frame(кн, bg=BG_CARD, width=10).pack(side="left")
        self._кнопка(кн, "Выйти", lambda: self.машина.обработать("выйти"),
                     bg=BG_CARD, fg=TEXT_SECONDARY, hover_bg=BG_WINDOW, border=BORDER_CARD,
                     font=("", 10), padx=20, pady=7, side="left")

    def _мониторинг(self):
        self._шапка()

        основной = tk.Frame(self, bg=BG_WINDOW)
        основной.pack(fill="both", expand=True, padx=20, pady=18)

        # === Верхний ряд: 3 карточки статистики ===
        ряд_стат = tk.Frame(основной, bg=BG_WINDOW)
        ряд_стат.pack(fill="x", pady=(0, 16))

        self._lbl_проверено, _ = self._карточка_стат(
            ряд_стат, "Проверено за смену", "0 шт.", "",
            подпись="Партия №2026-88 • Корпус А-12", padx=(0, 8)
        )
        self._lbl_годные, self._lbl_годные_шт = self._карточка_стат(
            ряд_стат, "Годные изделия", "0.0%", "(0 шт.)",
            акцент=ACCENT_GREEN, подпись="Показатель в пределах нормы", padx=8
        )
        self._lbl_брак, self._lbl_брак_шт = self._карточка_стат(
            ряд_стат, "Выявлено брака", "0.0%", "(0 шт.)",
            акцент=ACCENT_RED, подпись="Допустимый порог: до 3.0%", padx=(8, 0)
        )

        # === Нижняя часть: 2 колонки ===
        низ = tk.Frame(основной, bg=BG_WINDOW)
        низ.pack(fill="both", expand=True)
        низ.columnconfigure(0, weight=3)
        низ.columnconfigure(1, weight=2)
        низ.rowconfigure(0, weight=1)

        # Левая колонка
        карт_виз = tk.Frame(низ, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1)
        карт_виз.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        заг_виз = tk.Frame(карт_виз, bg=BG_CARD)
        заг_виз.pack(fill="x", padx=18, pady=(16, 10))
        лев_заг = tk.Frame(заг_виз, bg=BG_CARD)
        лев_заг.pack(side="left")
        tk.Label(лев_заг, text="Визуальный контроль потока", bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 13, "bold")).pack(anchor="w")
        tk.Label(лев_заг, text="Камера №1 • Изделие «Корпус А-12»", bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 9)).pack(anchor="w")
        self._бейдж(заг_виз, "● Прямой эфир", BG_GREEN_SOFT, TEXT_GREEN, font_size=9, side="right", anchor="n")

        self.холст = tk.Canvas(карт_виз, height=300, bg=BG_CANVAS, highlightthickness=0)
        self.холст.pack(fill="both", expand=True, padx=18, pady=(4, 12))

        низ_виз = tk.Frame(карт_виз, bg=BG_CARD)
        низ_виз.pack(fill="x", padx=18, pady=(0, 16))
        self.л_статус_изделия = tk.Label(низ_виз, text="Ожидание изделия...", bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 10))
        self.л_статус_изделия.pack(side="left")
        self._кнопка(
            низ_виз, "Подробнее о дефекте →",
            lambda: self.машина.обработать("клик на проблемную зону / сигнал всплеска"),
            bg=BG_CARD, fg=ACCENT_BLUE, hover_bg=BG_ACTIVE_TAB, font=("", 10, "bold"),
            padx=10, pady=4, side="right"
        )
        self._кнопка(
            низ_виз, "Имитировать сбой (демо)",
            lambda: self.система.конвейер.вызвать_сбой(8, со_сколами=True),
            bg=BG_CARD, fg=ACCENT_RED, hover_bg=BG_RED_SOFT, border="#fca5a5",
            font=("", 9, "bold"), padx=10, pady=4, side="right"
        )

        # Правая колонка
        карт_оч = tk.Frame(низ, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1)
        карт_оч.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        заг_оч = tk.Frame(карт_оч, bg=BG_CARD)
        заг_оч.pack(fill="x", padx=18, pady=(16, 10))
        tk.Label(заг_оч, text="Очередь отбраковки и управление", bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 13, "bold")).pack(anchor="w")
        tk.Label(заг_оч, text="Последние проверенные изделия и команды механизма", bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 9)).pack(anchor="w")

        self.фрейм_очередь = tk.Frame(карт_оч, bg=BG_CARD)
        self.фрейм_очередь.pack(fill="both", expand=True, padx=18, pady=(0, 12))

        self.btn_конвейер = self._кнопка(
            карт_оч, "Остановить конвейер", self._стоп,
            bg=ACCENT_RED, fg=BG_CARD, hover_bg=ACCENT_RED_HOVER,
            font=("", 11, "bold"), padx=20, pady=12, fill="x", padx_dummy=None
        ) if False else None
        об_кн = tk.Frame(карт_оч, bg=BG_CARD)
        об_кн.pack(fill="x", padx=18, pady=(0, 16))
        self.btn_конвейер = self._кнопка(
            об_кн, "Остановить конвейер", self._стоп,
            bg=ACCENT_RED, fg=BG_CARD, hover_bg=ACCENT_RED_HOVER,
            font=("", 11, "bold"), padx=20, pady=12, fill="x"
        )

        self._обновить()

    def _карточка_стат(self, родитель, заголовок, значение, доп, акцент=TEXT_PRIMARY, подпись=None, padx=4):
        ф = tk.Frame(родитель, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1)
        ф.pack(side="left", fill="both", expand=True, padx=padx)
        внутр = tk.Frame(ф, bg=BG_CARD)
        внутр.pack(fill="both", expand=True, padx=18, pady=16)
        tk.Label(внутр, text=заголовок, bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 10)).pack(anchor="w")
        ряд = tk.Frame(внутр, bg=BG_CARD)
        ряд.pack(anchor="w", pady=(6, 0))
        л_зн = tk.Label(ряд, text=значение, bg=BG_CARD, fg=акцент, font=("", 24, "bold"))
        л_зн.pack(side="left")
        л_доп = tk.Label(ряд, text=доп, bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 11))
        if доп:
            л_доп.pack(side="left", padx=(8, 0), pady=(8, 0))
        if подпись:
            tk.Label(внутр, text=подпись, bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 9)).pack(anchor="w", pady=(6, 0))
        return л_зн, л_доп

    def _стоп(self):
        к = self.система.конвейер
        def действие():
            if к.работает:
                self.система.сценарии.принятие_оперативных_решений(self.пользователь, "остановка оператором", True)
            else:
                к.запустить()
            self._обновить()
        self._доступ(ОператорЛинии, действие)

    def _обновить(self):
        с = self.система.интерфейс.статистика
        годные = с.общее_число_изделий - с.число_дефектных_изделий
        проц_годных = (100.0 - с.процент_брака) if с.общее_число_изделий else 0.0

        self._lbl_проверено.config(text=f"{с.общее_число_изделий} шт.")
        self._lbl_годные.config(text=f"{проц_годных:.1f}%")
        self._lbl_годные_шт.config(text=f"({годные} шт.)")
        self._lbl_брак.config(text=f"{с.процент_брака:.1f}%")
        self._lbl_брак_шт.config(text=f"({с.число_дефектных_изделий} шт.)")

        # Холст камеры
        self.холст.delete("all")
        cw = max(self.холст.winfo_width(), 540)
        ch = max(self.холст.winfo_height(), 280)
        x_ц, y_ц = cw // 2, ch // 2 - 8
        изд = self.система.интерфейс.последнее_изделие
        if изд:
            ш, в_ = изд._физика["длина"] * 2.2, изд._физика["ширина"] * 2.1
            брак = изд.статус_контроля == "БРАК"
            # Корпус детали
            self.холст.create_rectangle(x_ц - ш / 2, y_ц - в_ / 2, x_ц + ш / 2, y_ц + в_ / 2,
                                        fill="#cbd5e1", outline="#94a3b8", width=2)
            # Круглое отверстие слева
            r = min(ш, в_) * 0.16
            self.холст.create_oval(x_ц - ш * 0.26 - r, y_ц - r, x_ц - ш * 0.26 + r, y_ц + r,
                                   fill=BG_CANVAS, outline="#475569", width=2)
            # Прямоугольное отверстие справа сверху
            self.холст.create_rectangle(x_ц + ш * 0.04, y_ц - в_ * 0.24, x_ц + ш * 0.34, y_ц + в_ * 0.04,
                                        fill=BG_CANVAS, outline="#475569", width=2)
            if брак:
                # Красная зона дефекта на кромке
                dx1, dy1 = x_ц + ш * 0.02, y_ц + в_ * 0.12
                dx2, dy2 = x_ц + ш * 0.42, y_ц + в_ * 0.54
                self.холст.create_rectangle(dx1, dy1, dx2, dy2, outline=ACCENT_RED, width=2)
                self.холст.create_rectangle(dx1, dy1 - 22, dx2, dy1, fill=ACCENT_RED, outline=ACCENT_RED)
                self.холст.create_text((dx1 + dx2) / 2, dy1 - 11, text="Дефект • БРАК", fill=BG_CARD, font=("", 9, "bold"))

            self.холст.create_text(16, ch - 16, anchor="w", fill="#cbd5e1", font=("", 9),
                                   text=f"Габариты: {изд._физика['длина']:.1f} × {изд._физика['ширина']:.1f} мм")
            self.л_статус_изделия.config(
                text=f"Изделие {изд.серийный_номер}: {'обнаружен брак' if брак else 'отклонений не выявлено'}",
                fg=TEXT_RED if брак else TEXT_SECONDARY
            )
        else:
            self.холст.create_text(cw // 2, ch // 2, text="Ожидание изделия на конвейере...", fill="#94a3b8", font=("", 11))
            self.л_статус_изделия.config(text="Ожидание изделия...", fg=TEXT_SECONDARY)

        # Очередь команд
        for видж in self.фрейм_очередь.winfo_children():
            видж.destroy()
        команды = list(reversed(self.система.исполнение.команды[-4:]))
        if not команды:
            tk.Label(self.фрейм_очередь, text="Очередь отбраковки пуста — брака пока нет",
                     bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 10)).pack(anchor="w", pady=12)
        for к in команды:
            статус = к.получить_статус()
            фон = BG_RED_SOFT if статус in ("выполнена", "в очереди", "повторена") else BG_CURRENT_SETTINGS
            рамка = "#fecaca" if фон == BG_RED_SOFT else BORDER_CARD
            стр = tk.Frame(self.фрейм_очередь, bg=фон, highlightbackground=рамка, highlightthickness=1)
            стр.pack(fill="x", pady=5)
            верх = tk.Frame(стр, bg=фон)
            верх.pack(fill="x", padx=12, pady=(8, 4))
            tk.Label(верх, text=f"Изделие №{к.ид_изделия}", bg=фон, fg=TEXT_PRIMARY, font=("", 10, "bold")).pack(side="left")
            self._бейдж(верх, статус, BG_CARD, TEXT_RED if фон == BG_RED_SOFT else TEXT_SECONDARY, font_size=8, side="right")

            низ_к = tk.Frame(стр, bg=фон)
            низ_к.pack(fill="x", padx=12, pady=(0, 8))
            tk.Label(низ_к, text=f"Приоритет: {к.приоритет}", bg=фон, fg=TEXT_SECONDARY, font=("", 9)).pack(side="left")
            self._кнопка(низ_к, "Повторить",
                         lambda: self._доступ(ОператорЛинии, lambda: (self.пользователь.повторить_отмененное_действие(), self._обновить())),
                         bg=BG_CARD, fg=TEXT_PRIMARY, hover_bg=BG_WINDOW, border=BORDER_CARD,
                         font=("", 8), padx=8, pady=2, side="right")
            tk.Frame(низ_к, bg=фон, width=6).pack(side="right")
            self._кнопка(низ_к, "Отменить",
                         lambda: self._доступ(ОператорЛинии, lambda: (self.пользователь.отменить_последнее_действие(), self._обновить())),
                         bg=BG_CARD, fg=TEXT_PRIMARY, hover_bg=BG_WINDOW, border=BORDER_CARD,
                         font=("", 8), padx=8, pady=2, side="right")

        # Кнопка конвейера
        if self.система.конвейер.работает:
            self.btn_конвейер.config(text="Остановить конвейер", bg=ACCENT_RED)
            self.btn_конвейер.bind("<Enter>", lambda _e: self.btn_конвейер.config(bg=ACCENT_RED_HOVER))
            self.btn_конвейер.bind("<Leave>", lambda _e: self.btn_конвейер.config(bg=ACCENT_RED))
        else:
            self.btn_конвейер.config(text="Запустить конвейер", bg=ACCENT_GREEN)
            self.btn_конвейер.bind("<Enter>", lambda _e: self.btn_конвейер.config(bg=ACCENT_GREEN_HOVER))
            self.btn_конвейер.bind("<Leave>", lambda _e: self.btn_конвейер.config(bg=ACCENT_GREEN))

    def _детали(self):
        self._шапка()
        карт = self._создать_карточку(self, fill="both", expand=True, padx=20, pady=20)
        tk.Label(карт, text="Подробности тревоги", bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 16, "bold")).pack(anchor="w", padx=24, pady=(20, 10))
        у = self.система.интерфейс.тревоги()
        текст = "\n\n".join(x.текст_сообщения for x in у[-6:]) or "Активных тревог нет."
        tk.Label(карт, text=текст, bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 11), justify="left", wraplength=820).pack(anchor="w", padx=24, pady=(0, 20))
        низ = tk.Frame(карт, bg=BG_CARD)
        низ.pack(fill="x", padx=24, pady=(0, 20))
        self._кнопка(низ, "Закрыть", lambda: self.машина.обработать("закрытие модального окна"),
                     bg=ACCENT_BLUE, fg=BG_CARD, hover_bg=ACCENT_BLUE_HOVER, padx=24, pady=9, side="right")

    def _профили(self):
        self._шапка()
        основной = tk.Frame(self, bg=BG_WINDOW)
        основной.pack(fill="both", expand=True, padx=20, pady=18)
        основной.columnconfigure(0, weight=1)
        основной.columnconfigure(1, weight=1)
        основной.rowconfigure(0, weight=1)

        # Левая колонка
        карт_проф = tk.Frame(основной, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1)
        карт_проф.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        внутр = tk.Frame(карт_проф, bg=BG_CARD)
        внутр.pack(fill="both", expand=True, padx=22, pady=20)

        tk.Label(внутр, text="Профиль изделия и допуски", bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 14, "bold")).pack(anchor="w")
        tk.Label(внутр, text="Настройка контролируемых параметров качества • Корпус А-12", bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 9)).pack(anchor="w", pady=(2, 16))

        tk.Label(внутр, text="Метод распознавания", bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 10)).pack(anchor="w", pady=(0, 4))
        self.алг = ttk.Combobox(внутр, values=list(ФабрикаАлгоритмов.ТИПЫ), state="readonly", font=("", 10))
        self.алг.set("нейросетевой")
        self.алг.pack(fill="x", pady=(0, 18))

        табл = tk.Frame(внутр, bg=BG_CARD)
        табл.pack(fill="x")
        табл.columnconfigure(0, weight=2)
        табл.columnconfigure(1, weight=1)
        табл.columnconfigure(2, weight=2)
        for col, т in enumerate(("Параметр", "Номинал", "Допустимое отклонение")):
            tk.Label(табл, text=т, bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 9, "bold"), anchor="w").grid(row=0, column=col, sticky="w", pady=(0, 8))

        self.поля = {}
        п = self.система.профиль
        for r, (к, отобр, ном) in enumerate((
            ("длина", "Длина детали", "120.0 мм"),
            ("ширина", "Ширина детали", "80.0 мм"),
            ("доля_брака_процент", "Допустимый % брака", "до 3.0%"),
        ), start=1):
            tk.Label(табл, text=отобр, bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 10), anchor="w").grid(row=r, column=0, sticky="w", pady=6)
            tk.Label(табл, text=ном, bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 10), anchor="w").grid(row=r, column=1, sticky="w", pady=6)
            v = tk.StringVar(value=str(п.норма(к).допустимый_порог))
            self.поля[к] = v
            об, _ = self._поле_ввода(табл, v, width=14, font=("", 10))
            об.grid(row=r, column=2, sticky="ew", pady=6)

        низ_п = tk.Frame(внутр, bg=BG_CARD)
        низ_п.pack(fill="x", pady=(20, 0))
        self._кнопка(низ_п, "Сохранить профиль", lambda: self._доступ(ИнженерПоКачеству, self._сохранить),
                     bg=ACCENT_BLUE, fg=BG_CARD, hover_bg=ACCENT_BLUE_HOVER, padx=20, pady=9, side="right")

        # Правая колонка
        карт_обор = tk.Frame(основной, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1)
        карт_обор.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        внутр2 = tk.Frame(карт_обор, bg=BG_CARD)
        внутр2.pack(fill="both", expand=True, padx=22, pady=20)

        tk.Label(внутр2, text="Состояние оборудования и калибровка", bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 14, "bold")).pack(anchor="w")
        tk.Label(внутр2, text="Диагностика камер и оптических датчиков линии", bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 9)).pack(anchor="w", pady=(2, 16))

        for о in ОБОРУДОВАНИЕ:
            ф = tk.Frame(внутр2, bg=BG_CURRENT_SETTINGS, highlightbackground=BORDER_CARD, highlightthickness=1)
            ф.pack(fill="x", pady=6)
            вн = tk.Frame(ф, bg=BG_CURRENT_SETTINGS)
            вн.pack(fill="x", padx=14, pady=12)
            лев = tk.Frame(вн, bg=BG_CURRENT_SETTINGS)
            лев.pack(side="left")
            tk.Label(лев, text=о, bg=BG_CURRENT_SETTINGS, fg=TEXT_PRIMARY, font=("", 10, "bold")).pack(anchor="w")
            self._бейдж(лев, "Калибровка в норме", BG_GREEN_SOFT, TEXT_GREEN, font_size=8, anchor="w", pady=(4, 0))
            self._кнопка(
                вн, "Зафиксировать калибровку",
                lambda о=о: self._доступ(ИнженерПоКачеству, lambda: (
                    self.система.сценарии.фиксация_дат_калибровок(self.пользователь, f"{о}: в норме"),
                    messagebox.showinfo("Калибровка", f"Калибровка зафиксирована: {о}")
                )),
                bg=BG_CARD, fg=ACCENT_BLUE, hover_bg=BG_ACTIVE_TAB, border=BORDER_CARD,
                font=("", 9, "bold"), padx=12, pady=6, side="right"
            )

    def _сохранить(self):
        с = self.система.сценарии
        с.выбор_алгоритма_детекции_брака(self.пользователь, self.алг.get())
        с.настройка_профилей_и_норм_брака(self.пользователь, self.система.профиль, [НормаБрака(к, float(v.get())) for к, v in self.поля.items()])
        messagebox.showinfo("Профиль", "Настройки профиля сохранены")

    def _рекомендации(self):
        self._шапка()
        основной = tk.Frame(self, bg=BG_WINDOW)
        основной.pack(fill="both", expand=True, padx=20, pady=18)

        карт = self._создать_карточку(основной, fill="both", expand=True)
        внутр = tk.Frame(карт, bg=BG_CARD)
        внутр.pack(fill="both", expand=True, padx=26, pady=24)

        tk.Label(внутр, text="Рекомендации по настройке допусков", bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 16, "bold")).pack(anchor="w")
        tk.Label(внутр, text="Автоматический расчёт на основе статистики проверенных изделий «Корпус А-12»",
                 bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 10)).pack(anchor="w", pady=(2, 18))

        р = self.пользователь.запросить_рекомендации() if isinstance(self.пользователь, ИнженерПоКачеству) else None
        п = self.система.профиль

        блоки = tk.Frame(внутр, bg=BG_CARD)
        блоки.pack(fill="x", pady=(0, 18))
        блоки.columnconfigure(0, weight=1)
        блоки.columnconfigure(1, weight=1)

        # ТЕКУЩИЕ НАСТРОЙКИ
        тек_блок = tk.Frame(блоки, bg=BG_CURRENT_SETTINGS, highlightbackground=BORDER_CARD, highlightthickness=1)
        тек_блок.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        т_вн = tk.Frame(тек_блок, bg=BG_CURRENT_SETTINGS)
        т_вн.pack(fill="both", expand=True, padx=18, pady=16)
        tk.Label(т_вн, text="ТЕКУЩИЕ НАСТРОЙКИ", bg=BG_CURRENT_SETTINGS, fg=TEXT_SECONDARY, font=("", 9, "bold")).pack(anchor="w", pady=(0, 10))
        tk.Label(т_вн, text=f"Допуск по длине: ±{п.норма('длина').допустимый_порог} мм", bg=BG_CURRENT_SETTINGS, fg=TEXT_PRIMARY, font=("", 11)).pack(anchor="w", pady=4)
        tk.Label(т_вн, text=f"Допуск по ширине: ±{п.норма('ширина').допустимый_порог} мм", bg=BG_CURRENT_SETTINGS, fg=TEXT_PRIMARY, font=("", 11)).pack(anchor="w", pady=4)
        tk.Label(т_вн, text=f"Порог тревоги по браку: {п.норма('доля_брака_процент').допустимый_порог}%", bg=BG_CURRENT_SETTINGS, fg=TEXT_PRIMARY, font=("", 11)).pack(anchor="w", pady=4)

        # РЕКОМЕНДУЕМЫЕ СИСТЕМОЙ
        рек_блок = tk.Frame(блоки, bg=BG_RECOMMENDED, highlightbackground="#86efac", highlightthickness=1)
        рек_блок.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        р_вн = tk.Frame(рек_блок, bg=BG_RECOMMENDED)
        р_вн.pack(fill="both", expand=True, padx=18, pady=16)
        tk.Label(р_вн, text="РЕКОМЕНДУЕМЫЕ СИСТЕМОЙ", bg=BG_RECOMMENDED, fg=TEXT_GREEN, font=("", 9, "bold")).pack(anchor="w", pady=(0, 10))
        if р:
            tk.Label(р_вн, text=f"Допуск по длине: ±{р.предлагаемый_порог} мм", bg=BG_RECOMMENDED, fg=TEXT_GREEN, font=("", 11, "bold")).pack(anchor="w", pady=4)
            tk.Label(р_вн, text=f"Допуск по ширине: ±{п.норма('ширина').допустимый_порог} мм", bg=BG_RECOMMENDED, fg=TEXT_PRIMARY, font=("", 11)).pack(anchor="w", pady=4)
            tk.Label(р_вн, text=f"Порог тревоги по браку: {п.норма('доля_брака_процент').допустимый_порог}%", bg=BG_RECOMMENDED, fg=TEXT_PRIMARY, font=("", 11)).pack(anchor="w", pady=4)
        else:
            tk.Label(р_вн, text="Рекомендаций пока нет\n(нужна роль инженера и ≥30 проверенных изделий)",
                     bg=BG_RECOMMENDED, fg=TEXT_SECONDARY, font=("", 11), justify="left").pack(anchor="w", pady=4)

        if р:
            обосн = tk.Frame(внутр, bg=BG_CURRENT_SETTINGS, highlightbackground=BORDER_CARD, highlightthickness=1)
            обосн.pack(fill="x", pady=(0, 18))
            tk.Label(обосн, text=f"Обоснование: {р.обоснование}", bg=BG_CURRENT_SETTINGS, fg=TEXT_PRIMARY,
                     font=("", 10), wraplength=900, justify="left", padx=14, pady=10).pack(anchor="w")

        кнопки = tk.Frame(внутр, bg=BG_CARD)
        кнопки.pack(fill="x")
        self._кнопка(кнопки, "Вернуться к профилю", lambda: self._перейти("UI_НастройкаПрофиля"),
                     bg=BG_CARD, fg=TEXT_PRIMARY, hover_bg=BG_WINDOW, border=BORDER_CARD,
                     font=("", 10), padx=16, pady=8, side="left")
        self._кнопка(кнопки, "Применить настройки",
                     lambda: self._доступ(ИнженерПоКачеству, lambda: р and (self.пользователь.применить_рекомендацию(р), messagebox.showinfo("Готово", "Порог обновлён"))),
                     bg=ACCENT_BLUE, fg=BG_CARD, hover_bg=ACCENT_BLUE_HOVER, padx=20, pady=9, side="right")

    def _отчётность(self):
        self._шапка()
        основной = tk.Frame(self, bg=BG_WINDOW)
        основной.pack(fill="both", expand=True, padx=20, pady=18)

        верх = tk.Frame(основной, bg=BG_WINDOW)
        верх.pack(fill="x", pady=(0, 14))
        tk.Label(верх, text="Период: текущая смена • Линия №1", bg=BG_WINDOW, fg=TEXT_SECONDARY, font=("", 10)).pack(side="left")
        self._кнопка(верх, "Скачать отчёт (CSV)", lambda: self._доступ(АдминистративнаяСтруктура, self._экспорт_csv),
                     bg=BG_CARD, fg=TEXT_PRIMARY, hover_bg=BG_ACTIVE_TAB, border=BORDER_CARD,
                     font=("", 10, "bold"), padx=14, pady=6, side="right")

        карт_гр = self._создать_карточку(основной, fill="both", expand=True, pady=(0, 16))
        внутр_гр = tk.Frame(карт_гр, bg=BG_CARD)
        внутр_гр.pack(fill="both", expand=True, padx=22, pady=18)

        заг_гр = tk.Frame(внутр_гр, bg=BG_CARD)
        заг_гр.pack(fill="x", pady=(0, 10))
        tk.Label(заг_гр, text="Динамика уровня брака", bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 14, "bold")).pack(side="left")
        self._lbl_тренд = self._бейдж(заг_гр, "Тренд: стабильный", BG_GREEN_SOFT, TEXT_GREEN, font_size=9, side="right")

        self.холст_график = tk.Canvas(внутр_гр, height=240, bg=BG_CARD, highlightthickness=0)
        self.холст_график.pack(fill="both", expand=True)
        self.холст_график.bind("<Configure>", lambda _e: self._нарисовать_график())

        карт_упр = self._создать_карточку(основной, fill="x")
        внутр_упр = tk.Frame(карт_упр, bg=BG_CARD)
        внутр_упр.pack(fill="x", padx=22, pady=18)

        tk.Label(внутр_упр, text="Управление производственной линией", bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 13, "bold")).pack(anchor="w", pady=(0, 10))
        ряд = tk.Frame(внутр_упр, bg=BG_CARD)
        ряд.pack(fill="x")
        self.реш = tk.StringVar(value="Плановое ТО: проверка направляющего штампа")
        об, _ = self._поле_ввода(ряд, self.реш, width=60)
        об.pack(side="left", fill="x", expand=True, padx=(0, 12))
        self._кнопка(
            ряд, "Утвердить решение",
            lambda: self._доступ(АдминистративнаяСтруктура, lambda: (
                self.система.сценарии.принятие_стратегических_решений_по_линиям(self.пользователь, self.реш.get()),
                messagebox.showinfo("Решение", "Стратегическое решение утверждено")
            )),
            bg=ACCENT_BLUE, fg=BG_CARD, hover_bg=ACCENT_BLUE_HOVER, padx=20, pady=9, side="right"
        )

        self._нарисовать_график()

    def _нарисовать_график(self):
        c = self.холст_график
        c.delete("all")
        w = max(c.winfo_width(), 960)
        h = max(c.winfo_height(), 230)
        pad_l, pad_r, pad_t, pad_b = 56, 28, 24, 38
        plot_w = w - pad_l - pad_r
        plot_h = h - pad_t - pad_b

        c.create_line(pad_l, h - pad_b, w - pad_r, h - pad_b, fill=BORDER_CARD, width=1)
        c.create_line(pad_l, pad_t, pad_l, h - pad_b, fill=BORDER_CARD, width=1)

        if isinstance(self.пользователь, АдминистративнаяСтруктура):
            _о, д = self.система.сценарии.формирование_сводных_отчетов_и_аналитика_динамики(self.пользователь)
            self._lbl_тренд.config(text=f"Тренд: {д.тренд}")
            данные = д.исторические_данные
        else:
            данные = []

        if not данные:
            данные = [2.4, 2.2, 1.9, 2.5, 2.1, 1.8, 1.7, 2.2, 2.0, 1.9]

        max_д = max(max(данные), 3.5)
        min_д = 0.0
        диап = max_д - min_д or 1.0

        # Горизонтальная сетка и порог 3%
        for val in (1.0, 2.0, 3.0):
            if val <= max_д:
                y = h - pad_b - (val - min_д) / диап * plot_h
                is_limit = (val == 3.0)
                c.create_line(pad_l, y, w - pad_r, y, fill="#fca5a5" if is_limit else "#f1f5f9",
                              width=1, dash=(4, 4) if is_limit else None)
                c.create_text(pad_l - 10, y, anchor="e", text=f"{val:.1f}%",
                              fill=ACCENT_RED if is_limit else TEXT_SECONDARY, font=("", 8))

        точки = []
        for i, зн in enumerate(данные):
            x = pad_l + i * plot_w / max(1, len(данные) - 1)
            y = h - pad_b - (зн - min_д) / диап * plot_h
            точки.append((x, y))
            c.create_text(x, h - pad_b + 16, text=f"{i + 1}", fill=TEXT_SECONDARY, font=("", 8))

        for i in range(len(точки) - 1):
            c.create_line(точки[i][0], точки[i][1], точки[i + 1][0], точки[i + 1][1], fill=ACCENT_BLUE, width=2.5)
        for x, y in точки:
            c.create_oval(x - 4, y - 4, x + 4, y + 4, fill=ACCENT_BLUE, outline=BG_CARD, width=1.5)

    def _экспорт_csv(self):
        open("report.csv", "wb").write(self.пользователь.сформировать_сводный_отчет("смена").экспортировать_в_файл("csv"))
        messagebox.showinfo("Экспорт", "Отчёт сохранён в report.csv")

    def _выход(self):
        длительность = "0 мин"
        if isinstance(self.пользователь, ОператорЛинии) and self.смена:
            self.система.сценарии.фиксировать_время_смены_и_передавать_данные(self.пользователь, завершить=True)
            сек = self.смена.рассчитать_длительность()
            длительность = f"{сек // 60} мин {сек % 60} с"
        ст = self.система.интерфейс.статистика

        контейнер = tk.Frame(self, bg=BG_WINDOW)
        контейнер.pack(expand=True, fill="both")

        карт = tk.Frame(контейнер, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=44, pady=36)
        карт.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(карт, text="Смена завершена", bg=BG_CARD, fg=TEXT_PRIMARY, font=("", 22, "bold")).pack(pady=(0, 4))
        tk.Label(карт, text="Данные смены успешно сохранены", bg=BG_CARD, fg=TEXT_SECONDARY, font=("", 11)).pack(pady=(0, 24))

        табл = tk.Frame(карт, bg=BG_CURRENT_SETTINGS, highlightbackground=BORDER_CARD, highlightthickness=1, padx=18, pady=14)
        табл.pack(fill="x", pady=(0, 24))

        строки = [
            ("Оператор:", self.пользователь.фио if self.пользователь else "—"),
            ("Длительность смены:", длительность),
            ("Всего проверено:", f"{ст.общее_число_изделий} шт."),
            ("Итоговый брак:", f"{ст.процент_брака:.1f}% ({ст.число_дефектных_изделий} шт.)"),
        ]
        for r, (пар, зн) in enumerate(строки):
            tk.Label(табл, text=пар, bg=BG_CURRENT_SETTINGS, fg=TEXT_SECONDARY, font=("", 10), anchor="w").grid(row=r, column=0, sticky="w", pady=4, padx=(0, 28))
            tk.Label(табл, text=зн, bg=BG_CURRENT_SETTINGS, fg=TEXT_PRIMARY, font=("", 10, "bold"), anchor="e").grid(row=r, column=1, sticky="e", pady=4)

        self._кнопка(карт, "Завершить работу", self.destroy,
                     bg=ACCENT_BLUE, fg=BG_CARD, hover_bg=ACCENT_BLUE_HOVER,
                     font=("", 11, "bold"), padx=32, pady=11, fill="x")

    def _тик(self):
        if self.машина.текущее in ("UI_Мониторинг", "UI_ДетальПроблемы", "UI_НастройкаПрофиля", "UI_Рекомендации", "UI_Отчётность") and not self.машина.завершено:
            self.система.шаг()
            if self.машина.текущее == "UI_Мониторинг":
                self._обновить()
        self.after(700, self._тик)


def запустить():
    Приложение().mainloop()