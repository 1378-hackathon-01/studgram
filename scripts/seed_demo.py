#!/usr/bin/env python3
"""Наполнение StudGram демо-данными через публичные HTTP API (Admin / Institution / Api).

Создаёт вузы → факультеты → группы, дисциплины с описанием заданий, недельное расписание
(с чётными/нечётными неделями) и студентов: часть одобрена, часть висит в заявках —
чтобы на демо показать одобрение в панели вуза.

Использование:
    API_URL=http://localhost:5222 ADMIN_LOGIN=admin ADMIN_PASSWORD=admin API_TOKEN=... \
        python3 scripts/seed_demo.py [--reset]

--reset  удалить и пересоздать вузы с теми же аббревиатурами (иначе существующие пропускаются:
         пароль пользователя вуза backend отдаёт только при создании).
В конце печатает логины/пароли панели вуза для каждого созданного вуза.
"""
import argparse
import json
import os
import random
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta

API_URL = os.getenv("API_URL", "http://localhost:5222").rstrip("/")
ADMIN_LOGIN = os.getenv("ADMIN_LOGIN", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin")
API_TOKEN = os.getenv("API_TOKEN", "")

LETI_SLOTS = [("08:00", "09:30"), ("09:50", "11:20"), ("11:40", "13:10"),
              ("13:40", "15:10"), ("15:30", "17:00"), ("17:20", "18:50")]
ITMO_SLOTS = [("08:20", "09:50"), ("10:00", "11:30"), ("11:40", "13:10"),
              ("13:30", "15:00"), ("15:20", "16:50"), ("17:00", "18:30")]
POLY_SLOTS = [("08:00", "09:40"), ("10:00", "11:40"), ("12:00", "13:40"),
              ("14:00", "15:40"), ("16:00", "17:40"), ("18:00", "19:40")]


def deadline(days: int) -> str:
    return (date.today() + timedelta(days=days)).strftime("%d.%m.%Y")


# (аббревиатура, название, преподаватель, описание для группы)
LETI_SUBJECTS = [
    ("ТРПО", "Технологии разработки программного обеспечения", "Андреева Е.А.",
     f"Курсовой проект по Waterfall: требования, архитектура, тестирование. "
     f"Пояснительная записка — до {deadline(9)}. Защита и демо (5 минут) — на последнем занятии."),
    ("БД", "Базы данных", "Смирнов П.В.",
     f"Лабораторная №4: нормализация схемы и индексы в PostgreSQL. Отчёт — до {deadline(5)}. "
     "Лабораторная №5 (транзакции и уровни изоляции) выдаётся на следующей паре."),
    ("ОС", "Операционные системы", "Кузнецов Д.С.",
     f"Лабораторная №3: процессы и сигналы в Linux. Сдать до {deadline(3)}. "
     "Допуск к экзамену — все 5 лабораторных."),
    ("МатСтат", "Теория вероятностей и математическая статистика", "Орлова Н.Г.",
     f"ИДЗ №2: проверка статистических гипотез (варианты в закрепе). Срок — {deadline(7)}. "
     "Контрольная работа — через две недели."),
    ("ВебТех", "Веб-технологии", "Волков А.И.",
     f"Лабораторная №6: SPA на React + REST API. Защита до {deadline(12)}. "
     "Репозиторий прислать ссылкой преподавателю."),
    ("ИнЯз", "Иностранный язык", "Миллер О.К.",
     f"Подготовить презентацию проекта на английском (5–7 слайдов) к {deadline(6)}."),
    ("Физра", "Физическая культура и спорт", "Белов С.С.",
     "Зачёт: посещаемость не менее 70% и сдача нормативов. Спортзал — корпус 4."),
    ("Электрон", "Электроника и схемотехника", "Зайцев В.М.",
     f"Лабораторная №2: усилительный каскад на транзисторе. Отчёт — до {deadline(4)}."),
    ("ТОЭ", "Теоретические основы электротехники", "Лебедева И.П.",
     f"РГР №1: расчёт цепей постоянного тока. Сдать до {deadline(10)}."),
    ("Матан", "Математический анализ", "Фёдоров К.Л.",
     f"Домашнее задание: Демидович №1520–1545. Коллоквиум — {deadline(8)}."),
]

ITMO_SUBJECTS = [
    ("АиСД", "Алгоритмы и структуры данных", "Петров М.А.",
     f"Контест №5 (деревья отрезков) — дедлайн {deadline(4)}. Задачи на платформе курса."),
    ("Прог", "Программирование", "Соколова Е.Д.",
     f"Лабораторная №3: коллекции и сериализация. Защита до {deadline(6)}."),
    ("ДМ", "Дискретная математика", "Никитин А.А.",
     f"Домашнее задание №7: производящие функции. Срок — {deadline(5)}."),
    ("ИнфБез", "Основы информационной безопасности", "Громов Р.В.",
     f"Эссе по модели угроз для учебного проекта — до {deadline(11)}."),
    ("ЛинАл", "Линейная алгебра", "Морозова Т.В.",
     f"Типовой расчёт №2: жорданова форма. Сдать до {deadline(7)}."),
    ("Англ", "Английский язык", "Тейлор Дж.",
     "Unit 6: читать текст и подготовить summary к следующему занятию."),
]

POLY_SUBJECTS = [
    ("ООП", "Объектно-ориентированное программирование", "Ковалёв И.Н.",
     f"Лабораторная №4: паттерны проектирования. Защита до {deadline(6)}."),
    ("СетиЭВМ", "Компьютерные сети", "Егоров Д.Ю.",
     f"Лабораторная №2: настройка VLAN в Cisco Packet Tracer. Отчёт до {deadline(5)}."),
    ("Физика", "Физика", "Павлова Л.А.",
     f"Лабораторная «Определение ускорения свободного падения» — отчёт до {deadline(3)}."),
    ("Экон", "Экономика", "Сидорова В.А.",
     f"Реферат по теме «Цифровая экономика» — до {deadline(14)}."),
]

INSTITUTIONS = [
    {
        "title": "Санкт-Петербургский государственный электротехнический университет «ЛЭТИ»",
        "abbreviation": "ЛЭТИ",
        "slots": LETI_SLOTS,
        "subjects": LETI_SUBJECTS,
        "faculties": [
            {"title": "Факультет компьютерных технологий и информатики", "abbreviation": "ФКТИ",
             "groups": {
                 "1378": ["ТРПО", "БД", "ОС", "МатСтат", "ВебТех", "ИнЯз", "Физра"],
                 "1381": ["БД", "ОС", "МатСтат", "ВебТех", "ИнЯз", "Физра"],
                 "1303": ["ТРПО", "БД", "ВебТех", "Матан", "ИнЯз"],
             }},
            {"title": "Факультет электроники", "abbreviation": "ФЭЛ",
             "groups": {
                 "1201": ["Электрон", "ТОЭ", "Матан", "ИнЯз", "Физра"],
                 "1205": ["Электрон", "ТОЭ", "МатСтат", "Физра"],
             }},
            {"title": "Факультет информационных измерительных и биотехнических систем",
             "abbreviation": "ФИБС",
             "groups": {
                 "1501": ["ОС", "МатСтат", "Матан", "ИнЯз"],
             }},
        ],
    },
    {
        "title": "Национальный исследовательский университет ИТМО",
        "abbreviation": "ИТМО",
        "slots": ITMO_SLOTS,
        "subjects": ITMO_SUBJECTS,
        "faculties": [
            {"title": "Факультет информационных технологий и программирования", "abbreviation": "ФИТиП",
             "groups": {
                 "M3101": ["АиСД", "Прог", "ДМ", "ЛинАл", "Англ"],
                 "M3102": ["АиСД", "Прог", "ДМ", "ЛинАл", "Англ"],
             }},
            {"title": "Факультет безопасности информационных технологий", "abbreviation": "ФБИТ",
             "groups": {
                 "N3150": ["ИнфБез", "Прог", "ЛинАл", "Англ"],
             }},
        ],
    },
    {
        "title": "Санкт-Петербургский политехнический университет Петра Великого",
        "abbreviation": "СПбПУ",
        "slots": POLY_SLOTS,
        "subjects": POLY_SUBJECTS,
        "faculties": [
            {"title": "Институт компьютерных наук и кибербезопасности", "abbreviation": "ИКНК",
             "groups": {
                 "5130904/30101": ["ООП", "СетиЭВМ", "Физика", "Экон"],
                 "5130904/30102": ["ООП", "СетиЭВМ", "Физика"],
             }},
        ],
    },
]

FIRST_NAMES = ["Александр", "Мария", "Иван", "Анна", "Дмитрий", "Екатерина", "Никита", "Полина",
               "Егор", "София", "Артём", "Виктория", "Максим", "Алина", "Кирилл", "Дарья"]
LAST_NAMES = ["Иванов", "Смирнов", "Кузнецов", "Попов", "Васильев", "Петров", "Соколов", "Михайлов",
              "Новиков", "Фёдоров", "Морозов", "Волков", "Алексеев", "Лебедев", "Семёнов", "Егоров"]
ROOMS = ["5-427", "5-305", "3-301", "3-412", "1-210", "2-114", "4-201", "7-103"]


class Api:
    def __init__(self, base: str):
        self.base = base

    def call(self, method: str, path: str, body=None, token: str = None, api_token: str = None):
        url = self.base + path
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Content-Type", "application/json")
        if token:
            req.add_header("Authorization", f"Bearer {token}")
        if api_token:
            req.add_header("API-Token", api_token)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode()
                return json.loads(raw) if raw.strip() else None
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"{method} {path} -> HTTP {e.code}: {e.read().decode()[:300]}") from None

    def login(self, scope: str, login: str, password: str) -> str:
        query = urllib.parse.urlencode({"login": login, "password": password})
        return self.call("GET", f"/{scope}/auth/login?{query}")["token"]


def female(first_name: str) -> bool:
    return first_name.endswith("а") or first_name.endswith("я")


def student_name(rng: random.Random) -> str:
    first = rng.choice(FIRST_NAMES)
    last = rng.choice(LAST_NAMES)
    if female(first):
        last += "а"
    return f"{last} {first}"


def week_schedule(rng: random.Random, subjects: list, slots: list) -> list:
    """Недельное расписание группы: 2–4 пары в день, иногда пары по чётным/нечётным неделям"""
    lessons = []
    days = [1, 2, 3, 4, 5] + ([6] if rng.random() < 0.5 else [])
    for day in days:
        first_slot = rng.randint(0, 2)
        count = rng.randint(2, 4) if day != 6 else 2
        for slot in range(first_slot, min(first_slot + count, len(slots))):
            start, end = slots[slot]
            room = rng.choice(ROOMS)
            if rng.random() < 0.25 and len(subjects) > 1:
                odd, even = rng.sample(subjects, 2)
                lessons.append((odd, day, start, end, "Odd", room))
                lessons.append((even, day, start, end, "Even", rng.choice(ROOMS)))
            else:
                lessons.append((rng.choice(subjects), day, start, end, "Every", room))
    return lessons


def seed_institution(api: Api, admin: str, spec: dict, reset: bool):
    existing = {i["abbreviation"]: i for i in api.call("GET", "/Admin/institutions", token=admin)}
    if spec["abbreviation"] in existing:
        if not reset:
            print(f"⏭  {spec['abbreviation']}: уже существует, пропускаю (используйте --reset)")
            return None
        api.call("DELETE", f"/Admin/institutions/{existing[spec['abbreviation']]['id']}", token=admin)
        print(f"🗑  {spec['abbreviation']}: удалён")

    creds = api.call("POST", "/Admin/institutions",
                     {"title": spec["title"], "abbreviation": spec["abbreviation"]}, token=admin)
    token = api.login("Institution", creds["login"], creds["password"])
    print(f"🎓 {spec['abbreviation']}: создан")

    for abbr, title, _, _ in spec["subjects"]:
        api.call("POST", "/Institution/subjects", {"title": title, "abbreviation": abbr}, token=token)
    subject_ids = {s["abbreviation"]: s["id"] for s in api.call("GET", "/Institution/subjects", token=token)}
    subject_info = {abbr: (teacher, content) for abbr, _, teacher, content in spec["subjects"]}

    for faculty in spec["faculties"]:
        api.call("POST", "/Institution/faculties",
                 {"title": faculty["title"], "abbreviation": faculty["abbreviation"]}, token=token)
    faculty_ids = {f["abbreviation"]: f["id"] for f in api.call("GET", "/Institution/faculties", token=token)}

    groups = []
    for faculty in spec["faculties"]:
        fid = faculty_ids[faculty["abbreviation"]]
        for group_title, group_subjects in faculty["groups"].items():
            api.call("POST", f"/Institution/faculties/{fid}/groups",
                     {"title": group_title, "abbreviation": group_title}, token=token)
        group_ids = {g["title"]: g["id"] for g in api.call("GET", f"/Institution/faculties/{fid}/groups", token=token)}

        for group_title, group_subjects in faculty["groups"].items():
            gid = group_ids[group_title]
            base = f"/Institution/faculties/{fid}/groups/{gid}"
            for abbr in group_subjects:
                api.call("POST", f"{base}/subjects/{subject_ids[abbr]}", token=token)
                api.call("PUT", f"{base}/subjects/{subject_ids[abbr]}", {"content": subject_info[abbr][1]}, token=token)

            rng = random.Random(f"{spec['abbreviation']}/{group_title}")
            lessons = week_schedule(rng, group_subjects, spec["slots"])
            for abbr, day, start, end, parity, room in lessons:
                api.call("POST", f"{base}/schedule", {
                    "subjectId": subject_ids[abbr], "dayOfWeek": day, "startTime": start, "endTime": end,
                    "weekParity": parity, "room": room, "teacher": subject_info[abbr][0],
                }, token=token)
            groups.append((faculty["abbreviation"], fid, group_title, gid, rng))
            print(f"   {faculty['abbreviation']} / {group_title}: дисциплин: {len(group_subjects)}, пар в неделю: {len(lessons)}")

    return {"creds": creds, "token": token, "groups": groups}


def seed_students(api: Api, institution_id: str, inst_token: str, groups: list):
    """Студенты без привязки к мессенджеру: ~2/3 одобрены, остальные ждут одобрения"""
    if not API_TOKEN:
        print("   ⚠️ API_TOKEN не задан — студентов не создаю")
        return
    approved = pending = 0
    for _, fid, group_title, gid, rng in groups:
        for i in range(rng.randint(5, 9)):
            student = api.call("POST", "/Api/students", {"fullName": student_name(rng)}, api_token=API_TOKEN)
            sid = student["id"]
            api.call("POST", f"/Api/students/{sid}/institution/{institution_id}", api_token=API_TOKEN)
            api.call("POST", f"/Api/students/{sid}/faculty/{fid}", api_token=API_TOKEN)
            api.call("POST", f"/Api/students/{sid}/group/{gid}", api_token=API_TOKEN)
            if i % 3 != 2:
                api.call("POST", f"/Institution/faculties/{fid}/groups/{gid}/students/requests/{sid}", token=inst_token)
                approved += 1
            else:
                pending += 1
    print(f"   студенты: {approved} одобрено, {pending} в заявках")


def main():
    parser = argparse.ArgumentParser(description="Наполнение StudGram демо-данными")
    parser.add_argument("--reset", action="store_true", help="пересоздать существующие демо-вузы")
    args = parser.parse_args()

    api = Api(API_URL)
    print(f"API: {API_URL}")
    admin = api.login("Admin", ADMIN_LOGIN, ADMIN_PASSWORD)

    created = []
    for spec in INSTITUTIONS:
        result = seed_institution(api, admin, spec, args.reset)
        if not result:
            continue
        me = api.call("GET", "/Institution/users/me", token=result["token"])
        seed_students(api, me["institution"]["id"], result["token"], result["groups"])
        created.append((spec["abbreviation"], result["creds"]))

    if created:
        print("\nДоступ в панель вуза:")
        for abbr, creds in created:
            print(f"  {abbr:6} логин: {creds['login']}  пароль: {creds['password']}")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as e:
        sys.exit(f"❌ {e}")
