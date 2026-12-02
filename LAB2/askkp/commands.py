"""Направление 2: контролируемое управление действиями (очередь, отмена, повтор, восстановление)."""
import heapq
import itertools
import json
from abc import ABC, abstractmethod

from .models import новый_id, сейчас


class IУправляемаяКоманда(ABC):
    @abstractmethod
    def выполнить(self) -> bool: ...
    @abstractmethod
    def отменить(self) -> bool: ...
    @abstractmethod
    def повторить(self) -> bool: ...
    @abstractmethod
    def получить_статус(self) -> str: ...


class БазоваяКоманда(IУправляемаяКоманда):
    def __init__(self, приоритет: int = 5):
        self.ид_команды = новый_id()
        self.метка_времени = сейчас()
        self.статус_исполнения = "создана"
        self.приоритет = приоритет

    def получить_статус(self): return self.статус_исполнения

    def выполнить(self):
        ok = self._применить()
        self.статус_исполнения = "выполнена" if ok else "сбой"
        return ok

    def отменить(self):
        ok = self._откатить()
        if ok: self.статус_исполнения = "отменена"
        return ok

    def повторить(self):
        ok = self._применить()
        if ok: self.статус_исполнения = "повторена"
        return ok

    @abstractmethod
    def _применить(self) -> bool: ...
    @abstractmethod
    def _откатить(self) -> bool: ...


class КомандаОтбраковкиИзделия(БазоваяКоманда):
    def __init__(self, ид_изделия, механизм, пневмо_задержка_мс: int = 20, приоритет: int = 2):
        super().__init__(приоритет)
        self.ид_изделия, self.пневмо_задержка_мс, self._механизм = ид_изделия, пневмо_задержка_мс, механизм

    def _применить(self): return self._механизм.активировать_изъятие(self.ид_изделия)
    def _откатить(self): return self._механизм.отменить_изъятие(self.ид_изделия)


class КомандаИзмененияПорогов(БазоваяКоманда):
    def __init__(self, профиль, параметр, новый_порог, приоритет: int = 4):
        super().__init__(приоритет)
        self.профиль, self.параметр, self.новый_порог = профиль, параметр, новый_порог
        self.старый_порог = профиль.состояние().get(параметр)

    def _применить(self):
        self.профиль.обновить_порог(self.параметр, self.новый_порог); return True

    def _откатить(self):
        if self.старый_порог is None: return False
        self.профиль.восстановить_порог(self.параметр, self.старый_порог); return True


class КомандаОстановкиКонвейера(БазоваяКоманда):
    def __init__(self, конвейер, причина: str, приоритет: int = 0):
        super().__init__(приоритет)
        self.конвейер, self.причина = конвейер, причина

    def _применить(self): self.конвейер.остановить(); return True
    def _откатить(self): self.конвейер.запустить(); return True


class ОчередьКоманд:
    def __init__(self):
        self._список_ожидания: list = []
        self._счёт = itertools.count()

    def добавить_команду(self, команда):
        команда.статус_исполнения = "в очереди"
        heapq.heappush(self._список_ожидания, (команда.приоритет, next(self._счёт), команда))

    def извлечь_следующую(self):
        return heapq.heappop(self._список_ожидания)[2] if self._список_ожидания else None

    def очистить_очередь(self): self._список_ожидания.clear()


class СнимокСостояния:
    def __init__(self, параметры: dict):
        self.ид_снимка = новый_id()
        self.метка_времени = сейчас()
        self.сериализованные_параметры = json.dumps(параметры, ensure_ascii=False)

    def получить_данные(self) -> str: return self.сериализованные_параметры


class МенеджерВосстановления:
    def __init__(self, получить_состояние, применить_состояние):
        self._получить, self._применить = получить_состояние, применить_состояние
        self.история_снимков: list = []

    def зафиксировать_контрольную_точку(self) -> СнимокСостояния:
        с = СнимокСостояния(self._получить()); self.история_снимков.append(с); return с

    def восстановить_после_сбоя(self, ид_снимка: str = None) -> None:
        с = next((x for x in self.история_снимков if x.ид_снимка == ид_снимка), None) if ид_снимка else (
            self.история_снимков[-1] if self.история_снимков else None)
        if с is not None:
            self._применить(json.loads(с.получить_данные()))


class ДиспетчерУправления:
    def __init__(self, очередь: ОчередьКоманд, менеджер: МенеджерВосстановления):
        self.очередь, self.менеджер = очередь, менеджер
        self.стек_отмены: list = []
        self.стек_повтора: list = []

    def отправить_в_работу(self, команда) -> bool:
        self.очередь.добавить_команду(команда)
        return self._обработать_очередь()

    def _обработать_очередь(self) -> bool:
        успех = True
        while (к := self.очередь.извлечь_следующую()) is not None:
            self.менеджер.зафиксировать_контрольную_точку()
            try:
                ok = к.выполнить()
            except Exception:
                ok = False
            if ok:
                self.стек_отмены.append(к); self.стек_повтора.clear()
            else:
                к.статус_исполнения = "сбой"
                self.менеджер.восстановить_после_сбоя()   # откат состояния при сбое
                успех = False
        return успех

    def отменить_последнее_действие(self) -> bool:
        if not self.стек_отмены: return False
        к = self.стек_отмены.pop()
        if к.отменить():
            self.стек_повтора.append(к); return True
        self.стек_отмены.append(к); return False

    def повторить_отмененное_действие(self) -> bool:
        if not self.стек_повтора: return False
        к = self.стек_повтора.pop()
        if к.повторить():
            self.стек_отмены.append(к); return True
        self.стек_повтора.append(к); return False
