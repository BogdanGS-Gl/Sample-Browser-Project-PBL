# Протокол несоответствий — аудит финальной версии

> Дата: 2026-11-20 · Метод: перекрёстная сверка текста `main.pdf` (извлечённый текст, 34 стр.) ↔ PCAS Guideline ↔ MANDATORY Template 2026 ↔ лекция «Mockups and user flows» ↔ диаграммный сет `ufd/src/` + `ufd_spec.md`.
> Статусы исправлений: ✅ уже покрыто промптами A2–A4 · 🔧 требуется правка диаграмм у координатора · ❓ требуется решение команды · ➕ новый workstream.

---

## 🔴 Критичные (блокируют финальную сдачу)

### K1. Канонический диапазон длины пассажа противоречив ВНУТРИ отчёта
- Abstract: «passages (4–30 seconds)» · FR-02 (§3.2.1): «4–30 second segment cards» · Value Prop: «4–30s segments»
- §2.2 (архитектура, стр. 12): «timestamps … **constrained between 4 and 60 seconds**»
- SWOT: «2–16 bar interval level» · US3 AC: «4-to-8 bar passages» (бары ≠ секунды, единицы смешаны)
- Наш сет зеркалит это: карточки S-02 «4–30 s», Activity-2 валидация «4–60 s».
**Следствие:** либо два диапазона с явной оговоркой (система принимает 4–60 с как cap хранения; discovery-карточки презентуют 4–30 с — тогда нужно ОДНО предложение в §3.2.1 и всё сходится), либо один диапазон с правкой §2.2/FR-02. ❓ решение → правка текста отчёта (A3).

### K2. Титульная страница: «Project Report — Midterm 1» при отчёте, содержащем Midterm 2
- Стр. 1 main.pdf. Противоречит фактическому составу и Template 2026 (единый финальный отчёт).
✅ Покрыто промптом A2 (шаг 3).

### K3. Impersonal style: отчёт систематически нарушает запрет Template 2026
- Примеры: «**Our** project … tackles this bottleneck directly» (Intro), «**our** team’s pivot» (§2.1), «**we** define three canonical User Stories» (§2.2), «**we** propose» (§2.2) — десятки вхождений по всем главам.
✅ Покрыто промптом A4 (шаг 1), но объём замен большой — заложить время.

### K4. Hi-fi mockups отсутствуют — а guideline требует их ДО UFD
- Guideline (Midterm 2, стр. 4): «wireframes → high-fidelity mock-ups. **Then**, connect these visuals into User Flow Diagrams». Лекция: 4 уровня визуализации, половина лекции про mockups.
- Отчёт §3.4.2 — только promise-текст («High-fidelity designs will reflect… mobile companion views»); реально существует лишь wireframe Figure 5 (Midterm 1).
- **Наш план A3 вставляет UFD, не закрывая §3.4.2** — нарушение порядка «visuals → UFD». ➕ Нужен workstream mockups (6 экранов, dark-mode, mobile companion view) до/вместе с интеграцией UFD. ❓ решение.

### K5. Обязательные структурные блоки Template 2026 отсутствуют в отчёте
- **List of Abbreviations** (обязателен; в тексте UFD, UML, MIR, API, DAW, ToS, SWOT…) — нет.
- **APPENDICES** (Appendix A – Sequence, B – Userflow) — нет.
- **Блок подписей с декларацией участия** на титуле — нет (шаблон: подпись = подтверждение вклада).
✅ Всё покрыто: A2 (титул), A3 (приложения), A4 (сокращения).

### K6. Подразделы §3.3.1–3.3.3 и §3.4.1–3.4.3 < 1 страницы (правило Template: ≥ 1 стр., 2 подраздела не на одной странице)
- Сейчас это placeholder-абзацы по 3–5 строк.
✅ Покрыто A3 (текст + рисунки раздуют до страницы) + A4 (шаг 2, контроль).

---

## 🟡 Средние (смысловые расхождения «модель ↔ текст»)

### M1. Состав акторов: текст §3.3.2 ≠ наш UC-граф
- Отчёт: **Music Producer, Community Contributor, System Moderator/Admin**.
- Наш UC: **Guest, Authenticated Producer (generalization от Guest), Moderator** (Community Contributor растворён в Producer).
**Следствие:** обновить §3.3.2 текстом под UC-граф (или наоборот перестроить UC). ❓ решение → правка A3.

### M2. UC-9/UC-10 не имеют опоры в SRS
- Moderator-функции («audit reported tags, resolve collisions, monitor ingestion health») упомянуты только в §3.3.2; во FR-01…FR-05 их нет → UC-9/10 висят без FR.
**Следствие:** добавить FR-06 (moderation & tag audit) и FR-07 (ingestion monitoring) в §3.2.1, либо пометить UC-9/10 как administrative extensions. ❓ решение → A3.

### M3. UC-7 (edit/delete crate) выходит за букву FR-05
- FR-05: «bookmark timestamped passages … and propose tags» — edit/delete не названы. US3 AC1 «persist across sessions» их подразумевает.
**Следствие:** одно слово в FR-05 («create, edit, delete») — и UC-7 трейсится чисто. → A3.

### M4. NFR-02: «≤ 1.5 s» в §3.2.2 vs «≤ 1.5–2.0 s keyframe drift» в US1 AC2 (§2.2) vs наша note в Sequence-2 «1.5–2.0 s»
**Следствие:** унифицировать в отчёте (рекомендация: NFR-02 «≤ 1.5 s target, bounded by keyframe alignment ≤ 2.0 s worst case») → A3/A4; наша note остаётся валидной.

### M5. Терминология крейта: «Personal Cloud Crate» vs «Smart Crates» (Pro tier, §2.3)
- Два имени одной сущности в одном отчёте; наш сет везде «Personal Cloud Crate / crate».
**Следствие:** унифицировать (Personal Cloud Crate; Pro-фича переименовать в «unlimited crates») → A3.

### M6. Наш «modal» — пятый тип узла, в лекции 4 символа (Start/End, Action/Screen, Decision, стрелка)
- Защита: p29–31 «context — allowed but sparingly» (цвет как контекст). Риск: ментор считает строго.
**Следствие:** либо держим фиолетовый (рекомендую — сканируемость), либо перекрашиваем модали в синий + суффикс «(modal)». ❓ решение → 🔧 диаграммы.

### M7. Ключевые слова Abstract: 8 штук при лимите Template «5–7»
**Следствие:** сократить до 7 (например, слить «Better Spotify» и «Sample Browser») → A4.

---

## 🟢 Низкие / косметические

### L1. Заголовок оглавления «Content» вместо «Contents» (стр. 3) → A2/A4.
### L2. References: у части записей нет даты доступа (Template требует DOI/URL + дату доступа единообразно) → A4.
### L3. Смешение единиц «секунды/бары» (4–30 s, 2–16 bar, 4–8 bar) — математически совместимо (~120 BPM), но канонизировать секунды, бары — скобками → A3.
### L4. «APPENDIX A – Sequence diagram» (шаблон, ед. ч.) vs у нас 2 диаграммы — озаглавить «Sequence diagrams» → A3.
### L5. Нумерация страниц: «печать номеров начинается с Introduction» — проверить в A2 (не верифицируемо по извлечённому тексту).
### L6. Теория ≤ 40%: главы 1–2 насыщены литературой — риск превышения; A4 (шаг 5) даёт оценку, решение за командой.

---

## Проверено и СОГЛАСОВАНО (несоответствий нет)

| Проверка | Результат |
| :--- | :--- |
| Activity-эскизы §3.3.1 ↔ наши Activity-1/2 | Порядок шагов совпадает (Discovery: query→intersection→render→select→cue→loop; Curation: marking→tags→filter→persist→appeal) |
| §3.3.3 планы ↔ Sequence-1/2 | Покрыты оба названных сценария + error recovery при stream unavailability |
| Figure 5 wireframe ↔ S-инвентарь | Track header, segmented timeline, filter panel, passage drawer = S-03 (+S-02 feed); противоречий нет |
| FR-01…05 ↔ покрытие флоу/UC | Полное (матрица §18); H4 вне диаграмм — корректно |
| Гость: discovery открыт / save гейтится ↔ FR-05 | Согласовано («Authenticated users shall be able to bookmark…») |
| Loop turnaround 100–300 ms, NFR-03 200 ms | Согласовано с US2 AC1 / §3.2.2 |
| Правила лекции (START/END, ≤3 веток, noun/verb, follow the user, break-down) | Внедрены ревизией D12–D15 |

---

## Сводка: что куда

| Несоответствие | Исполнитель | Промпт/шаг |
| :--- | :--- | :--- |
| K1 диапазон (после решения) | Antigravity | A3 + предложение в §3.2.1 |
| K2 титул | Antigravity | A2 |
| K3 impersonal | Antigravity | A4 |
| K4 mockups | **Координатор (генерация) + Antigravity (интеграция)** | ➕ новый WS + A3-дополнение |
| K5 сокращения/приложения/титул | Antigravity | A4 / A3 / A2 |
| K6 объём подразделов | Antigravity | A3+A4 |
| M1 акторы (после решения) | Antigravity | A3 |
| M2 FR-06/07 (после решения) | Antigravity | A3 |
| M3 FR-05 слово | Antigravity | A3 |
| M4 NFR-02 формулировка | Antigravity | A3 |
| M5 крейт-термин | Antigravity | A3 |
| M6 modal-цвет (после решения) | **Координатор** | 🔧 .mmd |
| M7 keywords | Antigravity | A4 |
| L1–L6 | Antigravity | A2–A4 |

---

## Итоговые решения по аудиту (2026-11-20, решения D19–D21)

| Пункт | Решение | Исполнение |
| :--- | :--- | :--- |
| K1 диапазон | D19: два диапазона с явной оговоркой в §3.2.1 (4–60 s — cap хранения/ингестии; 4–30 s — презентация карточек в discovery) | Antigravity, A3 шаг 1 |
| M1 акторы | D20: текст §3.3.2 переписывается под UC-граф (Guest / Authenticated Producer — включает роль Community Contributor / Moderator) | Antigravity, A3 шаг 3 |
| M2 UC-9/10 без FR | D20: добавлены FR-06 (moderation & tag audit), FR-07 (ingestion health monitoring) в §3.2.1 | Antigravity, A3 шаг 1 |
| K4 mockups | D21: координатор генерирует 6 hi-fi dark-mode мокапов (S-01, S-02, S-03 desktop, S-03 mobile, S-04, S-06) → интеграция в §3.4.2 | Координатор (готовится) + Antigravity A3 шаг 5 |
| M6 modal-цвет | Оставлен фиолетовый (защита: «context — allowed but sparingly», лекция p29–31) | без изменений |
| Остальные (K2, K3, K5, K6, M3, M4, M5, M7, L1–L6) | Уже покрыты промптами A2–A4 | в силе |

---

## Сет-комплаенс: состав набора vs PCAS Guideline (стр. 3–4) vs план отчёта §3.3

Проверка «есть всё, что требует guideline; нет ничего, чего не требует». Источник требований — дословный текст guideline: «model them via the use of UML Activity Diagrams … Requirements Analysis … encode this into UML Use Case diagrams … document any exchange of messages via the use of UML Sequence Diagrams … connect these visuals into User Flow Diagrams». Note: слова «component», «class diagram», «state», «deployment» в тексте guideline не встречаются (grep-проверка).

| # | Требование guideline | В наборе | Вердикт |
| :--- | :--- | :--- | :--- |
| 1 | UML Activity Diagrams (main + secondary Processes) | 2: Discovery & Audition Flow, Curation Pipeline | ✅ ровно по эскизу §3.3.1 отчёта (2 потока) |
| 2 | Requirements Analysis | текст SRS §3.2 (FR-01…07, NFR-01…03) — не диаграмма | ✅ (FR-06/07 добавляются A3, D20) |
| 3 | UML Use Case diagrams | 1 диаграмма на всех акторов (Guest/Producer/Moderator) | ✅ guideline число не фиксирует; соответствует §3.3.2 |
| 4 | UML Sequence Diagrams | 2: query lifecycle, cue/loop handshake (+recovery) | ✅ ровно две группы обменов, названные в §3.3.3 |
| 5 | Wireframes → hi-fi mockups | wireframe Figure 5 (уже в отчёте) + 6 mockups (D21) | ✅ «may range from…to…» покрыто обоими уровнями |
| 6 | User Flow Diagrams | мастер F0 + подфлоу F1–F6 (7) | ✅ одна плоская сеть (фраза ментора) + Break-It-Down |

| Лишнее-скан: типы диаграмм, НЕ требуемые guideline | Статус |
| :--- | :--- |
| Class Diagram | отсутствует ✅ |
| Component Diagram | отсутствует в наборе гл. 3 ✅ (в командном summary он упомянут, но в PDF guideline — нет; потребность в архитектуре закрыта существующим Figure 3 в §2.2 отчёта) |
| State Machine / Deployment / Object | отсутствуют ✅ |

Единственный артефакт набора, которого в guideline нет дословно: **Notation Legend** (справочная карточка нотации, 1 из 8 UFD-файлов). Это не флоу-диаграмма, а легенда. Рекомендация: оставить (стандартная практика, поддерживает «посмотрел и понял»); при требовании строгого минимума — удаляется правкой одного шага A3, нотация объясняется текстом §3.4.3.
