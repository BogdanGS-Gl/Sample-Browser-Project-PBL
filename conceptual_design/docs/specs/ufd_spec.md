# UFD Спецификация — Sample Browser

> Рабочий документ согласования (координатор ↔ заказчик). Исполнитель: Antigravity.
> Status: **Диаграммы v4 ✅ (13/13 чисто) · Мокап-сьют ✅ (7 экранов, HTML)** · Antigravity: A1-FIX→A2→A3→A4

---

## 0.1. Журнал утверждённых решений

| # | Решение | Уровень |
| :--- | :--- | :--- |
| D1 | Исходник — Mermaid flowchart, рендер в SVG/PNG (kroki.io / mmdc) | формат |
| D2 | Выдача: мастер-карта F0 (Appendix B) + поддиаграммы per flow (§3.4.3) | формат |
| D3 | Акторы UFD — только конечный пользователь (Guest, Authenticated Producer) | L0 |
| D4 | Формат обсуждения: спека-таблицы + превью-рендер в workspace до коммита | процесс |
| D5 | F6 (Publish Passage) включён в охват | L0 |
| D6 | Инвентарь экранов финализирован: S-01…S-06, без Profile/Settings | L0 |
| D7 | Артефакты: `conceptual_design/report/images/ufd/*.{mmd,png}` + правки `midterm2.tex` | L0 |
| D8 | Стратегия: UFD-первый, UML выводится из одобренного UFD через матрицу трейсабилити | план |
| D9 | Секвенция: полный набор UFD → полный набор UML → один пакет ментору → правки всего; версии простые до одобрения | план |
| D10 | UML-диаграммы также Mermaid (единый пайплайн рендера); артефакты `conceptual_design/report/images/uml/*.{mmd,png}`; Use Case — конвенция flowchart (stadium ≈ эллипс UC, пунктир = include/extend/generalization) | L3 |
| D11 | Промпты Antigravity — двумя волнами: W1 (коммит источников+рендеров, скрипт, без LaTeX — можно сейчас) / W2 (интеграция §3.3+§3.4.3 и Appendix A/B — только после ментора, слот [MENTOR FEEDBACK]) | L5 |
| D12 | Аудит по лекции ментора (Mockups and user flows): правила Start/End, one trigger/one success, ≤3 веток на ромб, noun/verb-грамматика, follow the user only, break it down — внедрены; таблица соответствия в спеке §24 и в пакете | L4-rev |
| D13 | «UFD может быть одним графом»: мастер-карта остаётся главным UFD-артефактом тела §3.4.3; подфлоу F1–F6 — Appendix B (Break It Down) | L4-rev |
| D14 | Все терминалы подфлоу — END-символы с подписью исхода (успех / отказ / → Fx); легенда: ENTRY/EXIT → START/END | L4-rev |
| D15 | Activity-1: 17 → 12 узлов; Activity-2: 14 → 12; свёртка микро-шагов в подписи рёбер, семантика FR/NFR сохранена; ссылки матрицы §18 обновлены | L4-rev |
| D16 | Финальная версия собирается в **LaTeX** с переносом правил Template 2026 в tum_report.cls/main.tex (поля 20/20/20/10 мм, Times 12pt, 1.5, подписи, page numbers) | финал |
| D17 | Глубина диаграмм финала = ревизия L4-rev (простые, 9–12 узлов, ≤3 ветки) — «посмотрел и понял» есть финальный стандарт; трейсабилити живёт в спеке | финал |
| D18 | 6 вопросов ментора закрыты дефолтами: мастер-карта inline в §3.4.3 + подфлоу в Appendix B · H4 — аргументация текстом · guest: discovery открыт, save/publish гейтится · F6 остаётся · 2 Sequence · модерация в теле Activity-2 | финал |
| D19 | K1 (аудит): канон — два диапазона с оговоркой в §3.2.1 (4–60 s cap хранения/ингестии, 4–30 s презентация discovery-карточек); диаграммы не трогаются | аудит |
| D20 | M1/M2 (аудит): §3.3.2 переписывается под UC-акторов (Guest, Authenticated Producer с ролью Community Contributor внутри, Moderator/Admin) + в SRS добавляются FR-06 (tag audit & moderation), FR-07 (ingestion health monitoring) — UC-9/10 получают опору | аудит |
| D21 | K4 (аудит): gap по hi-fi mockups закрывается — координатор генерирует 6 мокапов (S-01, S-02, S-03 desktop, S-03 mobile, S-04, S-06; dark-mode, единый стиль) → интеграция в §3.4.2 промптом A3; порядок guideline «mockups → UFD» восстановлен | аудит |
| D22 | Глазомерная ревизия v2 (требование «один взгляд — всё понятно»): один узел = один заголовок (без `<br/>`-описаний); S-коды и FR/NFR-теги убраны из лейблов (живут в спеке и подписях фигур); очевидные триггеры (app open, submit) не подписываются; подписи рёбер — короткие глагольные фразы; мастер-карта без F-тегов на рёбрах; UC — короткие глагольные названия без FR;Sequence-диаграммы не тронуты (сообщения — содержимое). §11–21 спеки сохраняют семантику, лейблы superseded | ревизия v2 |
| D23 | Комплаенс v3 по слайдам 17/19/27/28: (а) один END на флоу — выходы сливаются в единый END, исходы — подписи рёбер («a few ways out» = несколько рёбер, не узлов); (б) Action = прямоугольник (Action/Screen — один символ, p17; различие noun/verb, p28); (в) мастер-карта получила END; (г) глагольные подписи («open crate», «auth required», «try next»); UC-стадионы сохранены (UC-эллипсы — UML-конвенция, лекция UC не покрывает) | ревизия v3 |
| D24 | Ревизия v4 по внешнему ревью (Gemini): auth-гейт ДО visibility в F3 (закрыт guest-bypass к публикации); F2 — вход сразу в auto-loop (FR-03/04), состояние «unavailable notice»; F6 — авто-модерация с reject-петлёй; F4 — декомпозиция «осьминога» (empty-check после START, delete → повторная проверка крейта); F5 — полная sign-up ветка с валидацией; Activity: user-input узлы в начале, availability-ромб до seek, выход без сохранения («next user action?»), auth-узел вместо self-loop, [guards] + rounded actions + индиго-цвет системных шагов; UC: 9 UC (merge UC-1+UC-2), гексагональные акторы «actor», «include»/«extend»-гильеме, сплошная generalization, include→Authenticate убран (предусловие роли); Seq-2: alt ДО loop + getCurrentTime-поллинг; Seq-1: полосы активаций, q-параметр, 200 OK []; терминалы START/SUCCESS/EXIT (слайд 19 «one success»); ОТКЛОНЕНО: удаление диапазона 4–60 s (D19 в силе), YouTube-link/berrypacking как новые узлы (scope-note в тексте отчёта) | ревизия v4 |
| D25 | Мокап-сьют принят (Gemini, HTML): 7 экранов (+S5 Auth Modal), единый SVG-лого, Ryo Fukui, синхронные данные всех экранов, S3: Save passage + Back + YouTube-плашка, S4: Tier-1 по 3 категориям + credit/anonymous + validity-бейдж, S6: tier2-стилизация + 'today'. ВАЖНО: сьют зависит от CDN (Tailwind/шрифты/html2canvas) — в изолированном превью выглядит несвёрстанной; экспорт PNG — кнопкой в реальном браузере | мокапы |

---

## 0. Процесс построения

| Уровень | Содержание | Гейт |
| :--- | :--- | :--- |
| **L0** | Конвенции, акторы, инвентарь флоу и экранов, нотация | ✅ утверждён (D1–D7) |
| **L1** | Мастер-карта F0: скелет сети флоу | ✅ утверждена |
| **L2** | Поддиаграммы F1–F6: decision-точки, guards, циклы, ключевые ошибки (простые версии) | превью per flow → одобрение |
| **L3** | Матрица трейсабилити + вывод UML (Activity×2, Use Case×1, Sequence×2) из одобренного UFD | превью → одобрение |
| **L4** | Пакет ментору: 7 UFD + 5 UML + матрица + страница обоснования | один раунд ревью |
| **L5** | Правки по фидбеку ментора → полноразмерная интеграция в отчёт (§3.3, §3.4.3, Appendix A/B, LaTeX) | промпты Antigravity |

Стратегия (D8): UFD-первый; UML выводится из одобренного UFD через матрицу трейсабилити.
Секвенция (D9): UFD целиком → UML целиком → один пакет ментору → правка всего по фидбеку. Текущие версии — простые; полноразмерные делаются только после одобрения ментора.

На каждом уровне: я пишу спеку + рендерю превью → вы одобряете → я выдаю промпт Antigravity на коммит.

**Терминологическая рамка:** UFD — не UML. Разделение труда в отчёте: Activity Diagram (§3.3.1) = логика процессов *системы*; UFD (§3.4.3) = навигация *пользователя по экранам и состояниям*. Узел UFD — всегда экран/состояние UI или действие пользователя, никогда — внутренний шаг системы (API, БД).

---

## 1. Акторы

| Актор | Описание | Доступ |
| :--- | :--- | :--- |
| **Guest** | Неавторизованный посетитель | Discovery, фильтрация, auditioning. Сохранение в crate — запрещено (FR-05 требует authentication) |
| **Authenticated Producer** | Авторизованный пользователь | Всё выше + Personal Cloud Crates, тегирование, публикация |

Модератор/админ — **исключён** из UFD (его логика покрывается Use Case-моделью §3.3.2).

---

## 2. Инвентарь флоу

| ID | Флоу | Цель | Трейсабилити |
| :--- | :--- | :--- | :--- |
| **F0** | Master Map | Скелетная карта всех флоу как единой сети навигации | Appendix B |
| **F1** | Discovery & Filtering | Landing → фильтры по тегам → passage-карточки → прыжок в Track View на cue | FR-01, FR-02, FR-03; User Story 1 |
| **F2** | Auditioning | Луп пассажа между start/end до решения (сэмплить / следующий кандидат) | FR-03, FR-04; User Story 2 |
| **F3** | Curation | Mark start/end → тегирование → сохранение в Personal Crate | FR-05; User Story 3 |
| **F4** | Crate Management | Возврат к сохранённому пассажу → re-audition → реорганизация | FR-05 |
| **F5** | Guest → Auth Boundary | Любое gated-действие → Auth Modal → возврат к прерванной задаче | FR-05 |
| **F6** | Publish Passage | При тегировании: private (default) vs public → сабмит в community-каталог | FR-05; contingency pivot из §2.2 |

Правило: ошибки и recovery (видео недоступно/takedown, seek-drift, пустые результаты фильтра) — **встроенные alt-paths внутри соответствующего флоу**, не отдельные флоу.

---

## 3. Инвентарь экранов и состояний

Источник: wireframe Figure 5 (track header, segmented timeline, preset filter panel, passage drawer) + §3.4.1 component hierarchy.

| ID | Экран | Содержимое / примечание |
| :--- | :--- | :--- |
| **S-01** | Landing / Home | Входная точка, глобальный поиск, entry в F1 |
| **S-02** | Discovery Results | Лента passage-карточек (4–30s) с тегами; результаты фильтрации |
| **S-03** | Track View | Embedded IFrame player + segmented timeline + passage drawer. Ядро системы |
| S-03.a | — state: auto-loop | Клик карточки → seekTo(start) + авто-луп сразу (FR-03/04; idle выведен из UFD в v4) |
| S-03.e | — state: unavailable | Баннер недоступности видео (takedown / geo-block) |
| **S-04** | Tagging Modal | Mark start/end + назначение Tier-1/Tier-2 пресетов + выбор private/public |
| **S-05** | Auth Modal | Sign up / Log in; возврат к прерванному действию после успеха |
| **S-06** | Personal Crate | Список сохранённых пассажей (timestamp-указатели + теги) |

Модалки (S-04, S-05) — отдельные узлы: это отдельные контексты взаимодействия, а не состояния фона.

---

## 4. Нотация (Creately UFD → Mermaid)

Превью легенды: `ufd/previews/00_legend.svg` (исходник `ufd/src/00_legend.mmd`).

| UFD-элемент (Creately) | Mermaid | Стиль |
| :--- | :--- | :--- |
| Entry point | `((text))` circle | красная заливка |
| Exit / End | `((("EXIT")))` double circle | красная заливка |
| Экран / состояние экрана | `["NAME"]` rectangle | синяя заливка |
| Модальное окно | `["NAME"]` rectangle | фиолетовая заливка (S-04, S-05) |
| Действие пользователя | `(["verb..."])` stadium | зелёная заливка |
| Decision | `{question?}` rhombus | жёлтая заливка |
| Триггер перехода | label на стрелке | «click X», «tap Y» |
| Guard-условие | label в `\|...\|` | «signed in?», «video available» |

Язык узлов и подписей — **английский** (язык отчёта).

---

## 5. Правила гранулярности

1. Узел = экран **или** отдельное различимое состояние одного экрана (S-03.a/S-03.b).
2. Системные шаги (API-вызовы, записи в PostgreSQL, фильтрация на бэкенде) — **не узлы** (территория Activity/Sequence).
3. Decision-узел — только если ветвление видит пользователь (выбор, guard-ошибка), не внутренняя логика системы.
4. Лимит читаемости: ≤ 15 узлов на поддиаграмму флоу; мастер-карта — только экраны и переходы между флоу, без внутренностей.
5. Циклы (audition loop, «next candidate») разрешены и поощряются — это суть workflow.

---

## 6. Нейминг и трейсабилити

- Флоу: `F0…F6`; экраны: `S-01…`; состояния: `S-xx.a/b`; decision: `D-xx` (в спеке; в самих диаграммах — только человекочитаемые labels).
- Каждая поддиаграмма в шапке спеки несёт строку трейсабилити: FR-xx / US-x / Hypothesis (H1–H4 где уместно).
- В отчёте: текст §3.4.3 со ссылками «Figure 3.x – User Flow: …», сами диаграммы — Appendix B (по MANDATORY Template 2026). Подводка в тексте до появления рисунка — обязательно.

---

## 7. Артефакты выдачи (коммит Antigravity)

| Артефакт | Путь в репо (предложение) |
| :--- | :--- |
| Mermaid-исходники | `conceptual_design/report/images/ufd/*.mmd` |
| Рендеры для LaTeX | `conceptual_design/report/images/ufd/*.png` (или .svg) |
| Правки текста | `conceptual_design/report/midterm2.tex` (§3.4.3 + `\appendix` / Appendix B) |

Рендер: mermaid-cli (mmdc) либо kroki.io — выбор зафиксируем в промпте L3.

---

## 8. Открытые вопросы L0

✅ Закрыты решениями D5–D7 (см. §0.1).

---

## 9. L1 — Мастер-карта F0 (на согласовании)

> Превью: `ufd/previews/10_master_map.svg` · исходник: `ufd/src/10_master_map.mmd`
> Трейсабилити: Appendix B; объединяет FR-01…FR-05, US1–US3.

### 9.1. Принципы уровня L1

- Только экраны и переходы **между** флоу; внутренние ветвления (decision, alt-paths, состояния S-03.a/b) — уровень L2.
- Только happy paths; guard «guest → auth» показан как явная пара рёбер (F5), детализация — в L2.
- **Намеренно нет EXIT-узла:** crate-digging — циклический workflow; мастер-карта по определению guideline — «network through which a user moves». Точки входа/выхода per flow появятся в поддиаграммах L2 по конвенции Creately.
- На каждом ребре — UI-триггер + ID флоу в скобках: карта читается как «сеть флоу», а не просто граф экранов.

### 9.2. Таблица переходов мастер-карты

| # | Откуда | Куда | Триггер (UI) | Флоу |
| :--- | :--- | :--- | :--- | :--- |
| 1 | ENTRY | S-01 Landing | app open | — |
| 2 | S-01 | S-02 | submit search / apply preset filters | F1 |
| 3 | S-02 | S-03 | click passage card | F1→F2 |
| 4 | S-03 | S-02 | back to results / next candidate | F2 loop |
| 5 | S-03 | S-04 | click «Save passage» | F3 |
| 6 | S-04 | S-05 | guest: auth required | F5 |
| 7 | S-05 | S-04 | login success — resume tagging | F5 |
| 8 | S-04 | S-03 | save to crate (private default) — resume digging | F3 |
| 9 | S-04 | S-02 | toggle public + submit to community catalog | F6 |
| 10 | S-02 | S-06 | open Personal Crate (global nav) | F4 |
| 11 | S-06 | S-03 | click saved passage → re-audition | F4→F2 |

### 9.3. Что сознательно отложено на L2

- Состояния S-03.a (idle) / S-03.b (auditioning) и цикл лупа FR-04.
- Decision «private vs public» внутри S-04 (ребро 8 vs 9 —happy-развилка появится как ромб).
- Guest-ограничения Discovery (просмотр разрешён, сохранение — нет) как guard на рёбрах 3/5.
- Ошибки/recovery: видео недоступно, seek-drift, пустой результат фильтра, отказ от публикации.
- Exit-точки каждого флоу (abandon search, sample decision made, crate organized).

---

## 10. Конвенции L2 (поддиаграммы флоу) — v3, полное соответствие лекции

1. **Один START и один END на флоу** (слайды 17/19): «one trigger, one success, a few ways out» — несколько путей выхода реализуются как несколько рёбер, сливающихся в единый END (слайд 27 «Merging is allowed»); исход каждого выхода — подпись ребра («reject — back to F1», «cue jump → F2»).
2. **Action/Screen — один символ-прямоугольник** (слайд 17); различие грамматикой: Screen = noun phrase, Action = verb phrase (слайд 28). Зелёная заливка действий и фиолетовая модалей — «context, allowed but sparingly» (слайды 29–31).
3. **≤3 веток на Decision-ромб** (правило «Octopus», слайды 21–26); вложенность — ответственно. У экранов может быть несколько выходов.
4. **Сворачивание микро-шагов:** последовательные действия — в подписи рёбер; узлами остаются точки выбора и ключевые действия; один узел = один заголовок.
5. Подписи рёбер — короткие глагольные фразы; очевидные шаги не подписываются.
6. «Follow the user only» (слайд 33): системных шагов в UFD нет — только в UML.
7. Раскладка top→bottom (слайд 32); лимит ≤ 15 узлов сохраняется.

---

## 11. F1 — Discovery & Filtering ✅ (rev: 9 узлов / 10 рёбер)

> Превью: `ufd/previews/20_f1_discovery.svg` · Трейсабилити: FR-01, FR-02, FR-03; US1 AC1–AC2; H2.

| Узел | Тип | Описание |
| :--- | :--- | :--- |
| START | term | Открыто приложение |
| S-01 | screen | Landing / Home |
| S-02 | screen | Discovery Results — карточки 4–30 s |
| results found? | decision | Пустая выдача vs карточки |
| card matches digging goal? | decision | Оценка релевантности |
| click passage card | action | Выбор кандидата |
| END cue jump → F2 | term | Успех — handoff в audition |
| END → F4 crate | term | Обход через global nav |
| END session abandoned | term | Отказ |

Рёбра (10): START→S-01 (app open) · S-01→S-02 (submit query / presets) · S-02→D1 (after scanning) · D1→S-02 (no — refine/swap, loop) · D1→D2 (yes) · D2→S-02 (no — scan next, loop) · D2→A (yes) · A→END→F2 (cue jump) · S-02→END→F4 (global nav) · S-02→END abandon. Свёрнуты: ввод запроса и refine — в подписи рёбер.

---

## 12. F2 — Auditioning ✅ (rev: 9 узлов / 9 рёбер)

> Превью: `ufd/previews/30_f2_auditioning.svg` · Трейсабилити: FR-03, FR-04; US2 AC1; H1.

| Узел | Тип | Описание |
| :--- | :--- | :--- |
| START | term | Cue jump из F1/F4 |
| video available? | decision | Guard доступности |
| S-03.a | screen-state | Track View — idle |
| S-03.b | screen-state | Track View — auto-loop (FR-04) |
| passage fits sampling goal? | decision | 3 ветки (лимит соблюдён) |
| click «Save passage» | action | Успех |
| END takedown/geo-block → F1 | term | Recovery-выход |
| END reject → F1 | term | Отказ — next candidate |
| END → F3 tagging | term | Передача в curation |

Рёбра (9): START→D2 · D2→END1 (no) · D2→S-03.a (yes) · S-03.a→S-03.b (click marker — seekTo, loop on) · S-03.b→D1 (listen iterations) · D1→S-03.b (no — adjust boundaries / another section, loop) · D1→A (yes) · A→END3 (→ F3) · D1→END2 (reject). Свёрнуты: клик маркера, подгон границ, смена сегмента, возврат к ленте — в подписи рёбер.

---

## 13. F3 — Curation ✅ (rev: 10 узлов / 10 рёбер)

> Превью: `ufd/previews/40_f3_curation.svg` · Трейсабилити: FR-05; US3 AC1; H3.

| Узел | Тип | Описание |
| :--- | :--- | :--- |
| START | term | Из F2 «Save passage» |
| S-04 | modal | Tagging Modal — mark start/end |
| mark boundaries & assign Tier-1 | action | Свёртка двух действий с guard-лупом |
| Tier-1 set complete? | decision | Обязательность пресетов |
| visibility? | decision | private default vs public |
| signed in? | decision | Auth-гейт (FR-05) |
| END → F5 | term | Гость |
| END saved → F2 | term | Успех — resume digging |
| END → F6 | term | Public-ветка |
| END nothing saved | term | Отмена |

Рёбра (10): START→S-04 · S-04→A (set segment) · A→D1 · D1→A (no, loop) · D1→D3 (yes — optional Tier-2 + note) · D3→END→F6 (public) · D3→D2 (private — confirm save) · D2→END→F5 (no) · D2→END→F2 (yes — persist pointer) · S-04→END (cancel). Свёрнуты: Tier-2-действие, confirm-save, discard — в подписи рёбер.

---

## 14. F4 — Crate Management ✅ (rev: 8 узлов / 9 рёбер)

> Превью: `ufd/previews/50_f4_crate.svg` · Трейсабилити: FR-05; US3 AC1; H3.

| Узел | Тип | Описание |
| :--- | :--- | :--- |
| START | term | Open crate (global nav) |
| S-06 | screen | Personal Crate |
| crate empty? | decision | Empty state |
| END empty state → F1 | term | Start new dig |
| END re-audition → F2 | term | Cue jump по сохранённому |
| END edit → F3 | term | Редактор (edit mode) |
| END deleted | term | После confirm |
| END crate organized | term | Закрытие крейта |

Рёбра (9): START→S-06 · S-06→D1 · D1→END1 (yes) · D1→S-06 (no — browse) · S-06→S-06 (apply tag filter, loop) · S-06→END2 (click saved passage) · S-06→END3 (edit) · S-06→END4 (delete — confirm) · S-06→END5 (close). Свёрнуты: start-new-dig-действие, confirm-ромб — в подписи рёбер.

---

## 15. F5 — Guest → Auth Boundary ✅ (rev: 7 узлов / 8 рёбер)

> Превью: `ufd/previews/60_f5_auth.svg` · Трейсабилити: FR-05; resume-context.

| Узел | Тип | Описание |
| :--- | :--- | :--- |
| START | term | Gated-действие заблокировано |
| S-05 | modal | Auth Modal |
| has account? | decision | Ветка |
| credentials valid? | decision | Retry-луп |
| return to interrupted action | action | Контекст восстановлен |
| END resume tagging → F3 | term | Успех |
| END continue as guest | term | Отказ |

Рёбра (8): START→S-05 · S-05→D1 · D1→D2 (yes — log in) · D2→D1 (no — retry) · D2→A (yes) · D1→A (no — sign up) · A→END1 (resume) · S-05→END2 (cancel). Свёрнуты: log-in и sign-up действия — в подписи рёбер.

---

## 16. F6 — Publish Passage ✅ (rev: 6 узлов / 6 рёбер)

> Превью: `ufd/previews/70_f6_publish.svg` · Трейсабилити: FR-05; H3; contingency pivot.

| Узел | Тип | Описание |
| :--- | :--- | :--- |
| START | term | Из F3 (visibility = public) |
| S-04 | modal | Publish mode |
| profile credit or anonymous? | decision | Выбор атрибуции (Q10a) |
| submit to community catalog | action | Коммит |
| END published → F1 | term | Community feed |
| END stays private | term | Cancel — gatekeeping легализован |

Рёбра (6): START→S-04 · S-04→D1 (review preview) · D1→A (credit) · D1→A (anonymous) · A→END1 (published) · S-04→END2 (cancel).

---

## 17. Глоссарий (обновлён)

| Термин | Значение |
| :--- | :--- |
| START / END | Точка входа / исход задачи флоу (лекция: Start/End; «one trigger, one success, a few ways out») |
| END → Fx | END-символ с handoff-подписью — эстафета в другой флоу |
| Screen / Screen-state | Экран / различимое состояние одного экрана (S-03.a/b) |
| Modal | Модальное окно — отдельный контекст (S-04, S-05) |
| Action (stadium) | Действие пользователя (глагол) |
| Decision (rhombus) | Развилка; ≤3 веток («Octopus rule»), guard на исходящем ребре |
| Fold to edge | Свёртка микро-действия в подпись ребра (rev-приём) |
| Guard | Условие на ребре («signed in?», «video available?») |
| Loop | Цикл: audition-луп, refine, retry |
| Alt-path / Recovery | Восстановление: empty feed, takedown |
| Empty state | Спроектированная пустота с подсказкой |
| Auth-гейт | FR-05: сохранение/публикация — только авторизованным |
| Resume-context | Возврат к прерванному действию после auth |
| Cue jump | seekTo(start) по клику карточки/маркера (FR-03) |
| Auto-loop | Автовозврат playback к start по достижении end (FR-04) |
| Berrypicking | Ассоциативная навигация (Bates, H2) |
| Crate | Personal Cloud Crate — библиотека указателей (FR-05) |
| Private-first | Приватность по умолчанию (H3) |
| Gatekeeping | Скрытие сэмплов до релиза; cancel-ветка F6 |
| Tier-1 / Tier-2 | Обязательные пресеты / опциональные чипы |
| Community feed | Публичная лента каталога (S-02) |
| Profile credit | Атрибуция вклада (интервью Q10a) |
| Takedown / geo-block | Недоступность видео (SWOT W2) |

---

## 18. Матрица трейсабилити (rev — ссылки на узлы Activity обновлены)

| Флоу | Экраны/состояния UFD | Ключевые user-actions | FR | US/AC | H | Activity | Use Case | Sequence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| F0 Master | все | — | FR-01…05 | US1–3 | H1–H3 | A1 + A2 | UC-1…9 | S1 + S2 |
| F1 Discovery | S-01, S-02 | query/presets, refine, scan, click card | FR-01, 02, 03 | US1 AC1–2 | H2 | A1: n1–n7 | UC-1 | S1 |
| F2 Auditioning | S-03.a, S-03.e | auto-loop entry, adjust loop, save/reject | FR-03, 04 | US2 AC1 | H1 | A1: n8–n14 | UC-2 | S2 |
| F3 Curation | S-04 | drag bounds, Tier-1/2, visibility, save | FR-05 | US3 AC1 | H3 | A2: n2–n8 | UC-4, UC-5 | — |
| F4 Crate | S-06 | filter crate, re-audition, edit, delete | FR-05 | US3 AC1 | H3 | — | UC-7 | — |
| F5 Auth | S-05 | login/signup, resume context | FR-05 | — | — | A2: n5–d2b | UC-3 | — |
| F6 Publish | S-04 publish | preview, credit choice, submit | FR-05 | — | H3 | A2: n8–n12 | UC-6 | — |

Coverage: FR-01 → F1/UC-1/A1 · FR-02 → F1/UC-2/A1/S1 · FR-03 → F1+F2/UC-2,3/A1/S2 · FR-04 → F2/UC-3/A1/S2-loop · FR-05 → F3+F4+F5+F6/UC-4…8/A2. US1–3, H1–H3 покрыты. **H4 сознательно не покрыт** (гипотеза выбора каталогов — территория §2.3; обоснование в пакете ментору).

---

## 19. Activity-1 «Discovery & Audition Flow» ✅ (rev: 12 узлов)

> Превью: `ufd/previews/80_activity_discovery.svg` · Источник: F1+F2 через матрицу. Теги FR/NFR перенесены в подписи фигур и §19 спеки (D22).

| Узел | Тип | Содержимое |
| :--- | :--- | :--- |
| START | term | — |
| n2 | system | Receive & validate query vs preset taxonomy |
| n4 | system | Tag-intersection query, PostgreSQL ≤ 200 ms (NFR-03) |
| d1 | decision | results found? |
| n6 | system | Render passage cards 4–30 s (FR-02) |
| n7 | user | User selects passage card |
| n8 | system | Load pointer; initialize IFrame player |
| n10 | system | seekTo(start) (FR-03); activate loop listener |
| d2 | decision | video available? |
| n13 | system | Loop playback start→end (FR-04) |
| d3 | decision | user saves passage? |
| END | term | → Curation (Activity-2) |

Свёртки: пустая выдача → ребро d1→n2; ошибка доступности → ребро d2→n6; next candidate → ребро d3→n6; Save passage → ребро d3→END.

---

## 20. Activity-2 «Curation Pipeline» ✅ (rev: 12 узлов)

> Превью: `ufd/previews/85_activity_curation.svg` · Источник: F3+F5+F6 через матрицу.

| Узел | Тип | Содержимое |
| :--- | :--- | :--- |
| START | term | (Save passage) |
| n2 | user | Receive passage boundaries (mark start/end) |
| n4 | user | Assign mandatory Tier-1 preset tags |
| d1 | decision | Tier-1 complete? |
| d2 | decision | user signed in? (auth-гейт) |
| d3 | decision | visibility? |
| n7 | system | Persist pointer to private crate |
| n8 | system | Profanity & duplication filter |
| d4 | decision | passes moderation? |
| n10 | system | Persist to community catalog |
| n12 | system | Verify appeal threshold; index in feed |
| END | term | — |

Свёртки: валидация границ (4–60 s) → ребро START→n2; Tier-2 + note → ребро d1→d2; auth-handshake → self-loop d2; reject → ребро d4→END.

---

## 21. Use Case Diagram (v4)

Превью: `ufd/previews/90_use_case.svg` · 3 актора-гексагона («actor» Guest / Producer / Moderator; сплошная generalization Producer→Guest) · **9 UC**: UC-1 Discover & filter passages, UC-2 Audition & auto-loop, UC-3 Authenticate, UC-4 Save to crate, UC-5 Tag passage, UC-6 Publish, UC-7 Manage crate, UC-8 Audit tags, UC-9 Monitor ingestion · «include» UC-4→UC-5 · «extend» UC-6→UC-4; аутентификация (UC-3) — предусловие роли Producer (include→UC-8 убран как непоследовательный) · merge бывших UC-1/UC-2 (запрос-ответ ≠ две цели)

## 22. Sequence-1 — без изменений (4 lifeline, alt, NFR-03)

## 23. Sequence-2 — без изменений (5 lifeline, loop FR-04, alt takedown, NFR-02)

---

## 24. Соответствие правилам лекции ментора (Mockups and user flows, 53 слайда)

| Правило (слайд) | Статус | Где выполнено |
| :--- | :--- | :--- |
| Start/End символы (p17, p19) | ✅ | Все флоу F1–F6: один START, END с подписью исхода; легенда переименована |
| One trigger, one success, a few ways out (p19) | ✅ | Один триггер на флоу; путь успеха — вертикальная доминанта; 2–5 явных END |
| ≤3 веток на Decision (p21–26) | ✅ | Максимум 3 (ромб F2); октопусов нет |
| Merging is allowed (p27) | ✅ | Точки слияния: S-02 (F1), S-06 (F4) |
| Screen=noun, Action=verb (p28) | ✅ | S-01…S-06 существительные; действия/триггеры — глаголы |
| Context sparingly (p29–31) | ✅ | 4 семантических цвета + FR/NFR-метки |
| Follow the user only (p33) | ✅ | В UFD нет системных шагов; системные — только в UML |
| Break IT Down (p34) | ✅ | Мастер-карта + 6 подфлоу; UML по типам; Activity ≤ 12 узлов |
| UFD может быть одним плоским графом | ✅ | Мастер-карта — единая плоская сеть (8/11); подфлоу — Appendix B (D13) |
