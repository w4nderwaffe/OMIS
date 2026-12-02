"""БазаДанных (SQLite): по таблице на каждый класс-сущность. Используется классом ХранилищеДанных."""
import json
import sqlite3
import threading
from dataclasses import asdict, fields, is_dataclass


class БазаДанных:
    def __init__(self, путь: str = ":memory:"):
        self._con = sqlite3.connect(путь, check_same_thread=False)
        self._lock = threading.Lock()
        self._таблицы: set = set()

    @staticmethod
    def _сер(значение) -> str:
        def по_умолчанию(о):
            if is_dataclass(о): return asdict(о)
            if isinstance(о, bytes): return о.hex()
            return str(о)
        return json.dumps(значение, ensure_ascii=False, default=по_умолчанию)

    def сохранить(self, объект) -> None:
        имя = type(объект).__name__
        поля = [f.name for f in fields(объект)]
        with self._lock:
            if имя not in self._таблицы:
                колонки = ", ".join('"%s" TEXT' % п for п in поля)
                self._con.execute('CREATE TABLE IF NOT EXISTS "%s" (%s)' % (имя, колонки))
                self._таблицы.add(имя)
            self._con.execute('INSERT INTO "%s" VALUES (%s)' % (имя, ", ".join("?" * len(поля))),
                              [self._сер(getattr(объект, п)) for п in поля])
            self._con.commit()

    def выбрать(self, класс) -> list:
        имя = класс.__name__
        if имя not in self._таблицы: return []
        поля = [f.name for f in fields(класс)]
        with self._lock:
            строки = self._con.execute('SELECT * FROM "%s"' % имя).fetchall()
        return [dict(zip(поля, (json.loads(в) for в in с))) for с in строки]
