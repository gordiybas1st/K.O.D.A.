# Работа с KODA

Исходный KODA_SPEC.md хранит историю концепции. Текущие допущения и изменения вести в docs/engineering/DECISION_LOG.md и CHANGELOG.md. Использовать миллиметры в чертежах, SI и радианы в расчётном коде. Перед изменением геометрии сверить модель лапы, MJCF и чертёж. Технический параметр отмечать VERIFIED, CALCULATED, SIMULATED, EXPERIMENT_REQUIRED, ASSUMPTION, BLOCKED или REJECTED и прикладывать источник.

Проверки из корня: python -B -m unittest discover -s tests, python -B scripts/check_project.py. Протоколы физических испытаний не заполнять синтетическими данными. Полная закупка и производственные файлы требуют результатов испытания одной лапы и проверки рисков.
