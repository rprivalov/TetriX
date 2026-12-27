---
name: tetrix-chain
description: Выполнить issue TetriX по цепочке ролей (planner, tester, developer, reviewer, releaser). Используй для задач по коду этого репозитория или когда просят запустить отдельную роль. Только для агентов Perplexity.
---

# Цепочка ролей TetriX

1. Прочитай GIGACODE.md и docs/ROLES.md.
2. Выполни передачу работы по разделу «Работа по очереди» из GIGACODE.md.
3. Перед каждым шагом прочитай файл роли `.gigacode/agents/<роль>.md` и следуй ему.
   Права из docs/ROLES.md обязательны: planner, reviewer и security
   только читают файлы.
4. Порядок: planner, tester (тесты), developer, tester (pytest), reviewer,
   security при необходимости, docs, releaser.
   Для бага вместо первых трёх шагов используется debugger.
5. После каждого шага добавь строку в docs/TASKLOG.md с ролью в виде
   `роль (perplexity)`, затем покажи результат и жди подтверждения.

Поля `tools` и `approvalMode` в файлах ролей относятся к GigaCode
и технически права Perplexity не ограничивают.
