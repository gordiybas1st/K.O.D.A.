
> **Активный маршрут с 22.12.2026 — [KODA-Compact / MG90S](docs/mini/COMPACT.md).** Указания ниже для MG996R и 3S оставлены для истории. Не использовать для закупки Compact.

[Смета Compact](procurement/COMPACT.csv) · [Архив MG996R](procurement/MINI_N8R2.csv) · [Инструменты Compact](procurement/COMPACT_TOOLS.csv) · [Механика SovGVD](mechanical/COMPACT_CHECK.md) · [Архив R01](mechanical/Mini-R01.zip) · [R02](reports/FL_R02.md) · [R03](reports/R03.md) · [Прошивка](firmware/mini/)

> **Архив Mini N8R2** · [Прошивка, стенд и расчёт 21 840 ₽](docs/mini/N8R2.md). CALCULATED по MINI_N8R2.csv. Физическая приёмка — EXPERIMENT_REQUIRED.

# KODA • инженерный проект робота-компаньона

**Первый этап — обмер одной MG90S и проверка стенда.** На робот, монтаж и доставку заложено 14 068 ₽ при лимите 15 000 ₽. Остаток 932 ₽ предполагает доступ к мастерской и заёмным приборам. Сначала подтвердить доступ и цены. [Порядок закупки и испытаний](docs/mini/COMPACT.md).

## Сайт проекта

Статический сайт с обзором, интерактивной сметой, этапами, обучением и скачиваемыми документами находится в `docs/index.html`. Исходники — в `app/`.

Локальный запуск: `cd app && npm run dev`. Проверка и обновление публикационной копии: `npm test` и `npm run build`. Внешние npm-зависимости не требуются.

Для GitHub Pages: **Settings → Pages → Deploy from a branch**, выбрать основную ветку, папку **/docs** и сохранить. После загрузки этой ревизии в репозиторий GitHub покажет адрес публикации; локальная подготовка файлов сама по себе сайт не публикует.

## Документация

|Раздел|Документы и данные|
|---|---|
|Требования и аудит|[Требования](docs/engineering/REQUIREMENTS.md), [аудит](docs/engineering/ENGINEERING_AUDIT.md), [риски](docs/engineering/RISK_REGISTER.md), [нерешённые вопросы](docs/engineering/OPEN_QUESTIONS.md)|
|Физическая модель|[Масса](docs/engineering/MASS_BUDGET.md), [моменты](docs/engineering/TORQUE_CALCULATIONS.md), [кинематика](docs/engineering/KINEMATICS.md), [MuJoCo](simulation/mujoco/README.md)|
|Электроника|[Архитектура](docs/architecture/ARCHITECTURE.md), [GPIO](hardware/electronics/PINOUT.md), [проводка](hardware/wiring/WIRING.md), [питание](hardware/power/POWER_BUDGET.md)|
|Производство|[План CAD](mechanical/CAD_PLAN.md), [стенд](experiments/single_leg/SINGLE_LEG_PROTOTYPE.md), [сборка](docs/assembly/ASSEMBLY.md), [приёмка](docs/testing/ACCEPTANCE_CRITERIA.md)|
|Закупки|[BOM](hardware/BOM.md), [первая закупка](procurement/SHOPPING_LIST.md), [Excel](procurement/SHOPPING.xlsx), [сценарии бюджета](procurement/BUDGET.md)|
|Работа команды|[Маршрут](ROADMAP.md), [задачи](TASKS.md), [обучение](docs/education/LEARNING_PLAN.md), [журнал](CHANGELOG.md), [статус](PROJECT_STATUS.md)|

Проверки без оборудования из корня проекта:

```powershell
python -B -m unittest discover -s tests
python -B scripts/check_project.py
python -B calculations/balance.py
python -B -m calculations.load_cases
```

Для графика и симуляции установить matplotlib и mujoco в отдельное окружение, выполнить python -m calculations.plot_workspace и python simulation/mujoco/run.py. Начальные параметры геометрии — допущения. При изменении условия обновить модель и результаты в одной ревизии.

[Протокол повторной проверки](reports/VERIFICATION.md) · [Исходное инженерное задание](references/ENGINEERING_BRIEF.txt).
