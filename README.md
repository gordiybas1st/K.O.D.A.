[Смета Mini](procurement/MINI_N8R2.csv) · [Инструменты](procurement/MINI_TOOLS.csv) · [Прошивка](firmware/mini/)

> **Mini N8R2** · [Прошивка, стенд и расчёт 21 840 ₽](docs/mini/N8R2.md). CALCULATED по MINI_N8R2.csv. Физическая приёмка — EXPERIMENT_REQUIRED.

# KODA • инженерный проект робота-компаньона

**Текущий этап — выбор привода и подготовка одной испытательной лапы.** Начните с [главного паспорта проекта](PROJECT_GUIDE.md) и [карты документации](docs/DOCUMENTATION_INDEX.md). Для бюджетного стартового маршрута подготовлен полный [комплект KODA-mini](docs/mini/FUNCTIONAL_SPEC.md), [отдельный BOM](procurement/MINI_N8R2.csv) и [план реализации](docs/mini/IMPLEMENTATION_PLAN.md). Полная версия сохранена как цель развития.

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
