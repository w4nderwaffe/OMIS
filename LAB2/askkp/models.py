"""Классы предметной области — по диаграмме классов (пакеты «Пользователи и смены», «Хранение и обработка»,
«Анализ и детектирование брака», «Исполнительный контроль», «Интерфейсная подсистема и отчётность»)."""
from __future__ import annotations
import json
import uuid
from abc import ABC
from dataclasses import dataclass, field
from datetime import datetime


def новый_id() -> str:
    return uuid.uuid4().hex[:8]


def сейчас() -> datetime:
    return datetime.now()


# ---------------- Пользователи и смены ----------------
class Пользователь(ABC):
    """Абстрактный пользователь: #идПользователя, #фио, #логин."""

    def __init__(self, ид_пользователя: str, фио: str, логин: str):
        self._ид_пользователя, self._фио, self._логин = ид_пользователя, фио, логин
        self.сеанс_активен = False

    @property
    def ид_пользователя(self): return self._ид_пользователя
    @property
    def фио(self): return self._фио
    @property
    def логин(self): return self._логин

    def авторизоваться(self) -> bool:
        self.сеанс_активен = True       # проверка пароля выполнена СервисомАвторизации до создания объекта
        return self.сеанс_активен

    def завершить_сеанс(self) -> None:
        self.сеанс_активен = False


@dataclass
class РешениеОператора:
    описание: str
    статус: str
    рекомендация_системы: str = ""
    ид_решения: str = field(default_factory=новый_id)
    время_принятия: datetime = field(default_factory=сейчас)


@dataclass
class ДанныеСмены:
    время_начала: datetime = field(default_factory=сейчас)
    время_окончания: datetime | None = None
    статус_смены: str = "открыта"
    ид_записи: str = field(default_factory=новый_id)

    def рассчитать_длительность(self) -> int:
        """Длительность смены в секундах."""
        конец = self.время_окончания or сейчас()
        return int((конец - self.время_начала).total_seconds())


@dataclass
class СтратегическоеРешение:
    описание: str
    статус: str = "утверждено"
    ид_решения: str = field(default_factory=новый_id)
    дата_принятия: datetime = field(default_factory=сейчас)


# ---------------- Сбор данных (данные) ----------------
@dataclass
class ДанныеСенсора:
    тип_датчика: str
    значение_показателя: float
    единица_измерения: str = "мм"
    ид_данных: str = field(default_factory=новый_id)
    время_сбора: datetime = field(default_factory=сейчас)


@dataclass
class СнимокИзделия:
    формат_изображения: str = "JPEG"
    разрешение: str = "1920x1080"
    бинарные_данные: bytes = b""
    ид_снимка: str = field(default_factory=новый_id)
    время_записи: datetime = field(default_factory=сейчас)


# ---------------- Хранение и обработка (данные) ----------------
@dataclass
class ПартияПродукции:
    номер_партии: str = "2026-88"
    ид_партии: str = field(default_factory=новый_id)
    время_проверки: datetime = field(default_factory=сейчас)
    сигнал_о_всплеске_брака: bool = False
    текущий_процент_брака: float = 0.0
    _всего: int = 0
    _брак: int = 0

    def зарегистрировать_изделие(self, годен: bool) -> None:
        self._всего += 1
        self._брак += 0 if годен else 1
        self.текущий_процент_брака = 100 * self._брак / self._всего
        self.время_проверки = сейчас()


@dataclass
class ПроверяемоеИзделие:
    серийный_номер: str
    статус_контроля: str = "ожидает"
    ид_изделия: str = field(default_factory=новый_id)
    время_поступления: datetime = field(default_factory=сейчас)
    _физика: dict = field(default_factory=dict, repr=False)   # имитация: истинные свойства детали


@dataclass
class СтруктурированныеДанныеИзделия:
    вектор_параметров: dict
    ид_записи: str = field(default_factory=новый_id)
    дата_обработки: datetime = field(default_factory=сейчас)

    def извлечь_геометрические_признаки(self) -> dict:
        в = self.вектор_параметров
        return {"длина": в["длина"], "ширина": в["ширина"], "скол": в.get("скол", 0.0)}

    def нормализовать_параметры(self) -> None:
        self.вектор_параметров = {к: round(float(з), 3) for к, з in self.вектор_параметров.items()}


# ---------------- Анализ и детектирование ----------------
@dataclass
class НормаБрака:
    параметр_качества: str
    допустимый_порог: float
    тип_дефекта: str = "Нарушение геометрии"
    ид_нормы: str = field(default_factory=новый_id)
    дата_утверждения: datetime | None = None


@dataclass
class ПрофильБрака:
    наименование: str
    версия: str = "1.0"
    ид_профиля: str = field(default_factory=новый_id)
    дата_настройки: datetime = field(default_factory=сейчас)
    нормы: list = field(default_factory=list)           # 1..* НормаБрака («задаёт нормы»)
    номиналы: dict = field(default_factory=dict)        # расширение: номинальные размеры (на диаграмме отсутствуют)

    def валидировать_нормы(self) -> bool:
        имена = [н.параметр_качества for н in self.нормы]
        return bool(имена) and len(имена) == len(set(имена)) and all(н.допустимый_порог >= 0 for н in self.нормы)

    def норма(self, параметр: str) -> НормаБрака:
        return next(н for н in self.нормы if н.параметр_качества == параметр)

    def обновить_порог(self, параметр: str, новый_порог: float) -> None:
        try:
            self.норма(параметр).допустимый_порог = новый_порог
        except StopIteration:
            self.нормы.append(НормаБрака(параметр, новый_порог))

    def восстановить_порог(self, параметр: str, старый_порог: float) -> None:
        self.норма(параметр).допустимый_порог = старый_порог

    def состояние(self) -> dict:
        return {н.параметр_качества: н.допустимый_порог for н in self.нормы}

    def загрузить_состояние(self, пороги: dict) -> None:
        for п, з in пороги.items(): self.норма(п).допустимый_порог = з


@dataclass
class ВердиктОКачестве:
    дефект_обнаружен: bool
    тип_дефекта: str = ""
    достоверность_оценки: float = 1.0
    ид_изделия: str = ""                                # расширение: связь с изделием (на диаграмме отсутствует)
    ид_вердикта: str = field(default_factory=новый_id)
    время_анализа: datetime = field(default_factory=сейчас)

    @property
    def статус_качества(self) -> str:
        return "БРАК" if self.дефект_обнаружен else "ГОДЕН"


@dataclass
class ИсторическиеДанные:
    период: str
    значение: float
    частота_обновления: int = 1
    ид_записи: str = field(default_factory=новый_id)


@dataclass
class РекомендацияПоПорогам:
    предлагаемый_порог: float
    обоснование: str
    параметр: str = "длина"                             # расширение: к какой норме относится
    ид_рекомендации: str = field(default_factory=новый_id)
    дата_получения: datetime = field(default_factory=сейчас)


@dataclass
class Калибровка:
    статус_оборудования: str
    дата_калибровки: datetime = field(default_factory=сейчас)
    ид_калибровки: str = field(default_factory=новый_id)
    время_записи: datetime = field(default_factory=сейчас)


# ---------------- Исполнительный контроль ----------------
@dataclass
class УправляющаяКоманда:
    приоритет: int
    тип_действия: str
    задержка_срабатывания_мс: int = 20
    ид_изделия: str = ""                                # расширение: какое изделие изымать
    ид_команды: str = field(default_factory=новый_id)
    время_формирования: datetime = field(default_factory=сейчас)


# ---------------- Интерфейсная подсистема и отчётность ----------------
@dataclass
class СтатистикаБрака:
    общее_число_изделий: int = 0
    число_дефектных_изделий: int = 0
    процент_брака: float = 0.0
    период: str = "смена"
    ид_статистики: str = field(default_factory=новый_id)


@dataclass
class Уведомление:
    тип_уведомления: str
    текст_сообщения: str
    уровень_тревоги: str = "INFO"
    ид_уведомления: str = field(default_factory=новый_id)
    время_формирования: datetime = field(default_factory=сейчас)


@dataclass
class ДинамикаКачества:
    показатель: str
    период_анализа: str
    тренд: str = "стабильно"
    исторические_данные: list = field(default_factory=list)
    ид_динамики: str = field(default_factory=новый_id)


@dataclass
class Отчет:
    период: str
    содержание: str
    периодичность: str = "по требованию"
    ид_отчета: str = field(default_factory=новый_id)
    дата_формирования: datetime = field(default_factory=сейчас)

    def экспортировать_в_файл(self, формат: str = "csv") -> bytes:
        строки = [("период", self.период), ("периодичность", self.периодичность), *json.loads(self.содержание).items()]
        if формат == "csv":
            return "\n".join(";".join(map(str, с)) for с in строки).encode("utf-8-sig")
        if формат == "xlsx":
            import io, openpyxl            # необязательная зависимость
            книга = openpyxl.Workbook()
            for с in строки: книга.active.append([str(x) for x in с])
            буфер = io.BytesIO(); книга.save(буфер); return буфер.getvalue()
        if формат == "pdf":
            import io
            from reportlab.pdfgen import canvas   # необязательная зависимость; для кириллицы нужен TTF-шрифт
            буфер = io.BytesIO(); c = canvas.Canvas(буфер); y = 800
            for с in строки: c.drawString(50, y, " : ".join(map(str, с))); y -= 18
            c.save(); return буфер.getvalue()
        raise ValueError("Формат: csv, xlsx или pdf")


Отчёт = Отчет  # синоним (в ER-диаграмме — «Отчёт»)


def создать_профиль_по_умолчанию() -> ПрофильБрака:
    """Стартовый профиль «Корпус А-12» (значения — из макета «Профили и оборудование»)."""
    п = ПрофильБрака("Корпус А-12", "1.0", номиналы={"длина": 120.0, "ширина": 80.0})
    п.нормы += [НормаБрака("длина", 0.5, "Нарушение геометрии", дата_утверждения=сейчас()),
                НормаБрака("ширина", 0.3, "Нарушение геометрии", дата_утверждения=сейчас()),
                НормаБрака("скол", 0.0, "Скол кромки", дата_утверждения=сейчас()),
                НормаБрака("доля_брака_процент", 3.0, "Превышение доли брака", дата_утверждения=сейчас())]
    return п
