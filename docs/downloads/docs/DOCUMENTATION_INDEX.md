# Карта документации KODA

> **Активный маршрут с 22.12.2026 — [KODA-Compact / MG90S](../docs/mini/COMPACT.md).** Указания ниже для MG996R и 3S оставлены для истории. Не использовать для закупки Compact.


Документация разделена на действующий стартовый профиль **KODA-mini**, базовую полную версию и исторические материалы. Статусы и источники обязательны; документ с расчётом не заменяет физический протокол.

## Сайт проекта

- Публикационная статическая версия: `docs/index.html`; исходники: `app/`.
- Сайт содержит обзор обоих профилей, функции и ограничения, M0–M7, интерактивную смету, архитектуру, обучение, риски и 18 локальных документов для скачивания.
- Запуск: `cd app && npm run dev`; проверка: `npm test`; синхронизация с `docs/`: `npm run build`.
- GitHub Pages: **Settings → Pages → Deploy from a branch → основная ветка → /docs → Save**. Файлы подготовлены, но публикация выполняется после их загрузки в GitHub.

## Начать здесь

|Документ|Назначение|
|---|---|
|[Главный паспорт](../PROJECT_GUIDE.md)|Цели, профили, возможности, ограничения, текущее состояние и краткий маршрут|
|[Состояние проекта](../PROJECT_STATUS.md)|Подтверждённые результаты и блокировки|
|[Следующие действия](../NEXT_ACTIONS.md)|Конкретные ближайшие действия команды|
|[Журнал изменений](../CHANGELOG.md)|История ревизий|
|[Журнал решений](engineering/DECISION_LOG.md)|Действующие инженерные решения и условия пересмотра|

## KODA-mini — полный стартовый комплект

|Область|Документ|
|---|---|
|Функции и границы|[Функциональная спецификация](mini/FUNCTIONAL_SPEC.md)|
|Механика, электроника и ПО|[Технический проект](mini/TECHNICAL_DESIGN.md)|
|План реализации|[Этапы, роли, часы и выходы](mini/IMPLEMENTATION_PLAN.md)|
|Испытания|[Программа и приёмка](mini/TEST_AND_ACCEPTANCE.md)|
|Риски и неизвестное|[Риски и открытые вопросы](mini/RISKS_AND_OPEN_QUESTIONS.md)|
|Смета|[Сценарии бюджета](../procurement/BUDGET.md)|
|Обновление Mini|[Прошивка N8R2](mini/N8R2.md) · [Инструменты](../procurement/MINI_TOOLS.csv)|
|Машиночитаемая смета|[BOM mini CSV](../procurement/MINI_N8R2.csv)|
|Закупки|[Единая спецификация закупки](../procurement/KODA_MINI_PURCHASE_PLAN.md)|
|Обучение|[Программа для двух участников](education/LEARNING_PLAN.md)|
|Безопасность|[Общие условия допуска](safety/SAFETY.md)|

## Полный KODA — базовая версия для развития

|Область|Документы|
|---|---|
|Требования|[Реестр требований](engineering/REQUIREMENTS.md)|
|Архитектура|[Motion / Gateway / ПК](architecture/ARCHITECTURE.md)|
|Комплектующие|[Обоснование](../hardware/COMPONENT_SELECTION.md), [основной BOM](../hardware/BOM.md)|
|Электроника|[GPIO](../hardware/electronics/PINOUT.md), [проводка](../hardware/wiring/WIRING.md), [питание](../hardware/power/POWER_BUDGET.md)|
|Механика|[CAD-план](../mechanical/CAD_PLAN.md), [кинематика](engineering/KINEMATICS.md)|
|Масса и нагрузки|[Масса](engineering/MASS_BUDGET.md), [моменты](engineering/TORQUE_CALCULATIONS.md)|
|Производство|[Стенд лапы](../experiments/single_leg/SINGLE_LEG_PROTOTYPE.md), [сборка](assembly/ASSEMBLY.md)|
|Испытания|[Общая программа](testing/TEST_PLAN.md), [допуски между этапами](testing/ACCEPTANCE_CRITERIA.md)|
|Закупки полной версии|[План](../procurement/PROCUREMENT_PLAN.md), [первая закупка](../procurement/SHOPPING_LIST.md)|
|Риски|[Реестр](engineering/RISK_REGISTER.md), [FMEA](engineering/FMEA.csv)|
|Исходные вопросы|[OPEN_QUESTIONS](engineering/OPEN_QUESTIONS.md)|
|Источники|[Журнал источников](research/SOURCES.md)|

## История и проверки

- [Исходная концепция KODA_SPEC](../KODA_SPEC.md) — история, не переписывать как текущий журнал решений.
- [Первоначальный аудит](engineering/ENGINEERING_AUDIT.md) — состояние первого разбора; отдельные замечания о референсе исторические.
- [Первый обзор](../reports/FIRST_REVIEW.md) и [проверка](../reports/VERIFICATION.md) — отчёты соответствующих ревизий.
- [Базовый маршрут](../ROADMAP.md) и [рабочие пакеты](../TASKS.md) — полная версия; mini использует собственный план.

## Правило согласования

При расхождении документов сначала сверить дату, профиль и статус. Новое решение записать в `DECISION_LOG.md`, изменение — в `CHANGELOG.md`, затем синхронно обновить требования, BOM, расчёты, CAD/MJCF и тесты. Нельзя менять цену или геометрию только в одном файле.
