# KODA • инженерный проект робота-компаньона

**Текущий этап — выбор привода и подготовка одной испытательной лапы.** Начните с [главного паспорта проекта](PROJECT_GUIDE.md) и [карты документации](docs/DOCUMENTATION_INDEX.md). Для бюджетного стартового маршрута подготовлен полный [комплект KODA-mini](docs/mini/FUNCTIONAL_SPEC.md), [отдельный BOM](procurement/KODA_MINI_BOM.csv) и [план реализации](docs/mini/IMPLEMENTATION_PLAN.md). Полная версия сохранена как цель развития.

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
