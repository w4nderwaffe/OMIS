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


class Приложение(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("АСККП — автоматизированный контроль качества"); self.geometry("980x640")
        self.система = СистемаКонтроляКачества()
        self.авторизация = СервисАвторизации(self.система)
        self.пользователь = None
        self.машина = МашинаСостоянийИнтерфейса(self._при_входе)
        self.машина.обработать("компоненты загружены")
        self.after(700, self._тик)

    # ---- отрисовка по состояниям ----
    def _при_входе(self, имя, _описание):
        for в in self.winfo_children(): в.destroy()
        {"UI_Авторизация": self._экран_входа, "UI_Ошибка": self._экран_ошибки, "UI_Мониторинг": self._мониторинг,
         "UI_НастройкаПрофиля": self._профили, "UI_Рекомендации": self._рекомендации,
         "UI_Отчётность": self._отчётность, "UI_Выход": self._выход, "UI_ДетальПроблемы": self._детали}.get(имя, lambda: None)()

    def _шапка(self):
        ш = ttk.Frame(self); ш.pack(fill="x", padx=8, pady=6)
        ttk.Label(ш, text="АСККП", font=("", 13, "bold")).pack(side="left")
        for текст, сост in ВКЛАДКИ:
            ttk.Button(ш, text=текст, command=lambda с=сост: self._перейти(с)).pack(side="left", padx=3)
        ttk.Button(ш, text="Завершить смену", command=lambda: self.машина.обработать("выход")).pack(side="right")
        ttk.Label(ш, text=f"{self.пользователь.роль}: {self.пользователь.фио}").pack(side="right", padx=8)

    def _перейти(self, сост):
        тек = self.машина.текущее
        карта = {"UI_Мониторинг": {"UI_НастройкаПрофиля": "Профили и нормы", "UI_Рекомендации": "Рекомендации ИИ", "UI_Отчётность": "Отчётность и аналитика"},
                 "UI_НастройкаПрофиля": {"UI_Мониторинг": "возврат", "UI_Рекомендации": "запросить рекомендации"},
                 "UI_Рекомендации": {"UI_Мониторинг": "возврат к мониторингу", "UI_НастройкаПрофиля": "возврат"},
                 "UI_Отчётность": {"UI_Мониторинг": "возврат"}, "UI_ДетальПроблемы": {"UI_Мониторинг": "закрытие модального окна"}}
        if тек == сост: return
        if сост in карта.get(тек, {}): self.машина.обработать(карта[тек][сост])
        else:                                    # через мониторинг, как в диаграмме
            self._перейти("UI_Мониторинг"); self._перейти(сост)

    def _доступ(self, класс, действие):
        if not isinstance(self.пользователь, класс):
            messagebox.showwarning("Нет доступа", "Действие недоступно для вашей роли"); return
        try: действие()
        except Exception as e: messagebox.showerror("Ошибка", str(e))

    # ---- экраны ----
    def _экран_входа(self):
        р = ttk.Frame(self, padding=30); р.pack(expand=True)
        ttk.Label(р, text="Вход в систему", font=("", 15, "bold")).pack()
        self.лог, self.пар = tk.StringVar(value="10492"), tk.StringVar(value="operator1")
        for подпись, перем, звезда in (("Табельный номер", self.лог, ""), ("Пароль", self.пар, "•")):
            ttk.Label(р, text=подпись).pack(anchor="w"); ttk.Entry(р, textvariable=перем, show=звезда, width=34).pack()
        ttk.Label(р, text="Производственный участок").pack(anchor="w")
        ttk.Combobox(р, values=["Линия №1 — Корпусные детали"], state="readonly", width=31).pack()
        ttk.Label(р, text="Демо: 10492/operator1, 20001/engineer1, 30001/admin1", foreground="gray").pack(pady=4)
        ttk.Button(р, text="Войти в систему", command=self._войти).pack(fill="x", pady=8)

    def _войти(self):
        try:
            self.пользователь = self.авторизация.войти(self.лог.get(), self.пар.get())
            if isinstance(self.пользователь, ОператорЛинии): self.смена = self.пользователь.зафиксировать_начало_смены()
            else: self.система.контроллер_сбора.запустить_опрос()
            self.машина.обработать("успех входа")
        except ОшибкаАвторизации as e:
            self.ошибка = str(e); self.машина.обработать("ошибка входа")

    def _экран_ошибки(self):
        ttk.Label(self, text=self.ошибка, foreground="red", font=("", 13)).pack(pady=40)
        ttk.Button(self, text="Повторить", command=lambda: self.машина.обработать("повтор")).pack()
        ttk.Button(self, text="Выйти", command=lambda: self.машина.обработать("выйти")).pack(pady=6)

    def _мониторинг(self):
        self._шапка()
        self.л_стат = ttk.Label(self, font=("", 12)); self.л_стат.pack(pady=6)
        self.л_тревога = ttk.Label(self, foreground="red", font=("", 11, "bold")); self.л_тревога.pack()
        self.холст = tk.Canvas(self, width=520, height=200, bg="#1e293b"); self.холст.pack(pady=6)
        self.спис = tk.Listbox(self, height=7, width=90); self.спис.pack()
        к = ttk.Frame(self); к.pack(pady=6)
        ttk.Button(к, text="Отменить", command=lambda: self._доступ(ОператорЛинии, self.пользователь.отменить_последнее_действие)).pack(side="left", padx=4)
        ttk.Button(к, text="Повторить", command=lambda: self._доступ(ОператорЛинии, self.пользователь.повторить_отмененное_действие)).pack(side="left", padx=4)
        ttk.Button(к, text="Остановить / запустить конвейер", command=self._стоп).pack(side="left", padx=4)
        ttk.Button(к, text="Подробнее о тревоге", command=lambda: self.машина.обработать("клик на проблемную зону / сигнал всплеска")).pack(side="left", padx=4)
        ttk.Button(к, text="Имитировать сбой (демо)", command=lambda: self.система.конвейер.вызвать_сбой(8)).pack(side="left", padx=4)
        self._обновить()

    def _стоп(self):
        к = self.система.конвейер
        self._доступ(ОператорЛинии, lambda: self.система.сценарии.принятие_оперативных_решений(self.пользователь, "остановка оператором", True) if к.работает else к.запустить())

    def _обновить(self):
        с = self.система.интерфейс.статистика
        self.л_стат.config(text=f"Проверено: {с.общее_число_изделий}   Годных: {с.общее_число_изделий - с.число_дефектных_изделий}   "
                                f"Брак: {с.процент_брака:.1f}% ({с.число_дефектных_изделий})   "
                                f"Конвейер: {'работает' if self.система.конвейер.работает else 'ОСТАНОВЛЕН'}")
        у = self.система.интерфейс.тревоги()
        self.л_тревога.config(text=у[-1].текст_сообщения if у else "")
        self.холст.delete("all")
        изд = self.система.интерфейс.последнее_изделие
        if изд:
            ш, в_ = изд._физика["длина"] * 2.4, изд._физика["ширина"] * 2.4
            self.холст.create_rectangle(260 - ш / 2, 100 - в_ / 2, 260 + ш / 2, 100 + в_ / 2, fill="#cbd5e1",
                                        outline="red" if изд.статус_контроля == "БРАК" else "#64748b", width=3)
            self.холст.create_text(10, 188, anchor="w", fill="white", text=f"{изд.серийный_номер}: {изд.статус_контроля}")
        self.спис.delete(0, "end")
        for к in reversed(self.система.исполнение.команды[-7:]):
            self.спис.insert("end", f"Изделие {к.ид_изделия} | приоритет {к.приоритет} | {к.получить_статус()}")

    def _детали(self):
        у = self.система.интерфейс.тревоги()
        ttk.Label(self, text="Подробности тревоги", font=("", 14, "bold")).pack(pady=10)
        ttk.Label(self, text="\n".join(x.текст_сообщения for x in у[-5:]) or "Тревог нет").pack()
        ttk.Button(self, text="Закрыть", command=lambda: self.машина.обработать("закрытие модального окна")).pack(pady=10)

    def _профили(self):
        self._шапка(); п = self.система.профиль
        р = ttk.Frame(self, padding=14); р.pack(fill="x")
        ttk.Label(р, text="Метод распознавания").grid(row=0, column=0, sticky="w")
        self.алг = ttk.Combobox(р, values=list(ФабрикаАлгоритмов.ТИПЫ), state="readonly", width=40)
        self.алг.set("нейросетевой"); self.алг.grid(row=0, column=1)
        self.поля = {}
        for i, (к, т) in enumerate((("длина", "Допуск по длине, ± мм"), ("ширина", "Допуск по ширине, ± мм"), ("доля_брака_процент", "Допустимый % брака")), 1):
            ttk.Label(р, text=т).grid(row=i, column=0, sticky="w"); v = tk.StringVar(value=str(п.норма(к).допустимый_порог)); self.поля[к] = v
            ttk.Entry(р, textvariable=v).grid(row=i, column=1, sticky="w")
        ttk.Button(р, text="Сохранить профиль", command=lambda: self._доступ(ИнженерПоКачеству, self._сохранить)).grid(row=4, column=1, sticky="w", pady=6)
        ттк = ttk.Frame(self, padding=14); ттк.pack(fill="x")
        ttk.Label(ттк, text="Состояние оборудования и калибровка", font=("", 12, "bold")).pack(anchor="w")
        for о in ОБОРУДОВАНИЕ:
            ф = ttk.Frame(ттк); ф.pack(fill="x"); ttk.Label(ф, text=о, width=34).pack(side="left")
            ttk.Button(ф, text="Зафиксировать калибровку", command=lambda о=о: self._доступ(ИнженерПоКачеству, lambda: self.система.сценарии.фиксация_дат_калибровок(self.пользователь, f"{о}: в норме"))).pack(side="left")

    def _сохранить(self):
        с = self.система.сценарии
        с.выбор_алгоритма_детекции_брака(self.пользователь, self.алг.get())
        с.настройка_профилей_и_норм_брака(self.пользователь, self.система.профиль, [НормаБрака(к, float(v.get())) for к, v in self.поля.items()])
        messagebox.showinfo("Профиль", "Сохранено")

    def _рекомендации(self):
        self._шапка()
        т = tk.Text(self, height=14, width=100); т.pack(padx=12, pady=10)
        р = self.пользователь.запросить_рекомендации() if isinstance(self.пользователь, ИнженерПоКачеству) else None
        п = self.система.профиль
        т.insert("end", f"Текущий допуск по длине: ±{п.норма('длина').допустимый_порог} мм\n")
        т.insert("end", f"Рекомендуемый: ±{р.предлагаемый_порог} мм\n{р.обоснование}" if р else "Рекомендаций нет (нужна роль инженера и ≥30 проверенных изделий).")
        ttk.Button(self, text="Применить настройки", command=lambda: self._доступ(ИнженерПоКачеству, lambda: р and self.пользователь.применить_рекомендацию(р))).pack()

    def _отчётность(self):
        self._шапка()
        т = tk.Text(self, height=12, width=100); т.pack(padx=12, pady=8)
        if isinstance(self.пользователь, АдминистративнаяСтруктура):
            о, д = self.система.сценарии.формирование_сводных_отчетов_и_аналитика_динамики(self.пользователь)
            т.insert("end", f"{о.содержание}\nТренд: {д.тренд}")
        else: т.insert("end", "Отчёты доступны административной структуре.")
        self.реш = tk.StringVar(); ttk.Entry(self, textvariable=self.реш, width=70).pack()
        ttk.Button(self, text="Утвердить решение", command=lambda: self._доступ(АдминистративнаяСтруктура, lambda: self.система.сценарии.принятие_стратегических_решений_по_линиям(self.пользователь, self.реш.get()))).pack(pady=4)
        def экспорт():
            open("report.csv", "wb").write(self.пользователь.сформировать_сводный_отчет("смена").экспортировать_в_файл("csv"))
        ttk.Button(self, text="Экспорт CSV", command=lambda: self._доступ(АдминистративнаяСтруктура, экспорт)).pack()

    def _выход(self):
        if isinstance(self.пользователь, ОператорЛинии) and self.смена:
            self.система.сценарии.фиксировать_время_смены_и_передавать_данные(self.пользователь, завершить=True)
        ст = self.система.интерфейс.статистика
        ttk.Label(self, text="Смена завершена", font=("", 16, "bold")).pack(pady=30)
        ttk.Label(self, text=f"Проверено: {ст.общее_число_изделий}\nБрак: {ст.процент_брака:.1f}% ({ст.число_дефектных_изделий})").pack()
        ttk.Button(self, text="Завершить работу", command=self.destroy).pack(pady=20)

    def _тик(self):
        if self.машина.текущее in ("UI_Мониторинг", "UI_ДетальПроблемы", "UI_НастройкаПрофиля", "UI_Рекомендации", "UI_Отчётность") and not self.машина.завершено:
            self.система.шаг()
            if self.машина.текущее == "UI_Мониторинг": self._обновить()
        self.after(700, self._тик)


def запустить():
    Приложение().mainloop()
