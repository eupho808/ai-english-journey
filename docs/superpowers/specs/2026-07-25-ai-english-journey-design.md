# AI English Journey — Technical Specification

**Version:** 1.1  
**Date:** 2026-07-25  
**Status:** Draft / Pending Approval  
**Author:** AI English Journey Team

---

> **AI English Journey is not an AI chatbot that teaches English. It is a learning operating system that combines structured educational content, adaptive learning algorithms, and AI assistance to guide a single student from A1 to IELTS.**

---

## 1. Vision & Goals

### 1.1 Mission

AI English Journey — персональная образовательная система, которая заменяет студенту личного репетитора английского уровня C2 + IELTS 9.

Это не "чат с LLM". Это программная система, которая:

- понимает уровень ученика;
- строит индивидуальный маршрут обучения;
- отслеживает ошибки и слабые места;
- адаптирует сложность и темп;
- тренирует все навыки языка;
- сопровождает от уровня A1 до B2/C1 и подготовки к IELTS.

### 1.2 Target User

- Студент 17 лет, текущий уровень английского A1.
- Нет возможности регулярно заниматься с дорогим преподавателем.
- Готов заниматься ежедневно 15–40 минут.
- Цель: достичь уровня B2/C1 и подготовиться к IELTS.

### 1.3 Priorities

1. **Личная польза** — приложение реально помогает выучить английский.
2. **Инженерная архитектура** — проект выглядит как production-система и становится сильной частью портфолио для поступления на Computer Science.
3. **Масштабируемость** — возможность безболезненно добавлять модули (Writing, Speaking, IELTS, новые AI-возможности).
4. **Публикация для других** — только после того, как система докажет свою эффективность.

### 1.4 Non-Goals

- Коммерциализация на первом этапе.
- Поддержка нескольких языков (кроме английского для изучения и русского для объяснений).
- Микросервисная архитектура.
- Социальные функции, совместное обучение, лидерборды.
- Платежи, подписки, админ-панель.

---

## 2. Ubiquitous Language

Единый язык проекта. Каждый термин имеет одно чёткое значение.

| Term | Definition | Responsibility |
|------|------------|----------------|
| **Student** | Пользователь, который учит английский. | Identity + learning profile. |
| **Student Model** | Цифровая модель ученика: уровень, цели, слабые места, стиль обучения. | Персонализация всех решений. |
| **Competency** | Единица знания или навыка (grammar topic, vocabulary set, speaking skill). | Центр учебного процесса. |
| **CompetencyProgress** | Состояние освоения конкретной компетенции конкретным учеником. | Метрики: mastery, confidence, retention, state. |
| **Learning Evidence** | Доказательство освоения: упражнение, ответ в разговоре, письмо. | Обновляет CompetencyProgress. |
| **Mistake Pattern** | Типичная ошибка, связанная с компетенцией. | AI-объяснения, целевые упражнения. |
| **Topic** | Логическая группа компетенций (например, "Present Simple"). | Структурирует курс. |
| **Lesson** | Учебный объект, объединяющий компетенции, словарь, шаблоны упражнений. | Единица контента. |
| **Exercise Template** | Шаблон для генерации упражнений одного типа. | Повторяемая практика. |
| **Study Session** | Единица обучения с целью и последовательностью заданий. | Daily Learning Loop. |
| **Daily Mission** | Персональный план обучения на день. | Формируется Learning Engine. |
| **Learning Engine** | Мозг системы: readiness, routing, daily mission, review. | Принимает все учебные решения. |
| **Learning Graph** | Граф компетенций с prerequisite-зависимостями. | Определяет порядок изучения. |
| **Learning Content Model (LCM)** | Структурированная доменная модель образовательного контента. | Knowledge as Source of Truth. |
| **Pedagogy Strategy** | Алгоритм преподавания конкретной темы. | Этапы обучения. |
| **AI Orchestrator** | Компонент, выбирающий провайдера, модель и prompt. | Управляет AI-вызовами. |
| **Recommendation** | Слой предложений (книги, темы, упражнения). | Никогда не принимает решения самостоятельно. |
| **Progress** | Read model для dashboard и аналитики. | Только отображает агрегированные данные. |
| **Learning Event** | Телеметрия обучения: started lesson, failed exercise, opened hint. | Анализ эффективности обучения. |

---

## 3. Architecture Principles

### 3.1 Core Principles

| # | Principle | Meaning |
|---|-----------|---------|
| 1 | **Knowledge is Source of Truth** | LLM не определяет учебную программу. Курс живёт в структурированной базе знаний. |
| 2 | **AI as Intelligence Layer** | AI используется только там, где приносит реальную ценность: объяснения, генерация примеров, анализ ошибок, адаптация. |
| 3 | **Single-User Experience, Multi-User Architecture** | Архитектура поддерживает множество пользователей, но MVP не тратит время на лишние возможности. |
| 4 | **Modular Monolith** | Ясные границы модулей, но один процесс. Проще, чем микросервисы, но масштабируемее, чем спагетти-код. |
| 5 | **Evolutionary Architecture** | Ясные точки расширения, но реализуем только то, что нужно сейчас. No speculative abstractions. |
| 6 | **Learning is a Graph** | Английский язык представлен как граф компетенций с зависимостями, а не как список уроков. |
| 7 | **Every Decision Must Earn Its Place** | Каждое техническое решение отвечает на вопрос: "Поможет ли это выучить английский или сделает проект сильнее как инженерное портфолио?" |

### 2.2 Engineering Rules

- Не использовать заглушки, если можно сделать рабочую функциональность.
- Не создавать просто CRUD-приложение.
- Не писать большой код без проектирования.
- Сначала архитектура, потом реализация.
- Все сервисы работают с User Context, а не с "текущей записью".
- Никакой модуль не обращается напрямую к OpenAI / Gemini / Claude — только через AI Service.

---

## 4. High-Level Architecture

### 4.1 System Context

```
┌─────────────────────────────────────────────────────────────┐
│                        User                                 │
│              (Web Browser / PWA later)                      │
└───────────────────────┬─────────────────────────────────────┘
                        │ HTTPS
┌───────────────────────▼─────────────────────────────────────┐
│                   Next.js Frontend                          │
│  - Daily Mission Screen                                     │
│  - Journey Map                                              │
│  - Library                                                  │
│  - Progress                                                 │
└───────────────────────┬─────────────────────────────────────┘
                        │ REST / WebSocket (later)
┌───────────────────────▼─────────────────────────────────────┐
│                 FastAPI Backend (Modular Monolith)          │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │    users     │  │ student_model│  │ learning_content │   │
│  └──────────────┘  └──────────────┘  └──────────────────┘   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │ learning_graph│  │learning_engine│  │     grammar     │   │
│  └──────────────┘  └──────────────┘  └──────────────────┘   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │  vocabulary  │  │study_sessions│  │learning_analytics│   │
│  └──────────────┘  └──────────────┘  └──────────────────┘   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │   progress   │  │recommendation│  │       ai         │   │
│  └──────────────┘  └──────────────┘  └──────────────────┘   │
│  ┌──────────────┐                                            │
│  │ notifications│                                            │
│  └──────────────┘                                            │
└───────────────────────┬─────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
┌───────▼──────┐ ┌──────▼──────┐ ┌─────▼──────┐
│  PostgreSQL  │ │    Redis    │ │ Object Store│
│  (main DB)   │ │ (cache,     │ │  (audio,    │
│              │ │ sessions)   │ │  files)     │
└──────────────┘ └─────────────┘ └─────────────┘
```

### 4.2 Layered Backend Architecture

```
┌────────────────────────────────────────────┐
│              API Layer                      │
│  (FastAPI routers, request validation)      │
├────────────────────────────────────────────┤
│           Application Layer                 │
│  (services, use cases, orchestration)       │
├────────────────────────────────────────────┤
│            Domain Layer                     │
│  (entities, value objects, domain services) │
├────────────────────────────────────────────┤
│         Infrastructure Layer                │
│  (repositories, AI providers, cache, email) │
└────────────────────────────────────────────┘
```

**Domain Layer Independence:** сущности `StudentModel`, `Competency`, `CompetencyProgress`, `Topic`, `Lesson`, `LearningEvidence`, `MistakePattern` не зависят от FastAPI, SQLAlchemy, Redis, OpenAI. Они — чистый Python.

**Clean Architecture Inside Modules:** каждый модуль имеет те же слои:

```
module/
  ├── api/              # Presentation Layer (FastAPI routers)
  ├── application/      # Application Layer (use cases, DTOs)
  ├── domain/           # Domain Layer (entities, value objects, domain services)
  └── infrastructure/   # Infrastructure Layer (repositories, clients, ORM)
```

### 4.3 Learning Content Layers

```
Knowledge Layer        (PostgreSQL)
   Topics, Lessons, Competencies, Graph, CEFR
          │
          ▼
Pedagogy Layer         (Python code)
   Learning Strategies, Exercise Templates, Mastery Criteria
          │
          ▼
Generation Layer       (AI Service)
   AI-generated examples, explanations, personalized exercises
          │
          ▼
        Student
```

---

## 5. Module Structure

### 5.1 Backend Modules

| Module | Responsibility |
|--------|----------------|
| `users` | Регистрация, аутентификация, JWT/refresh tokens, identity. |
| `student_model` | Цифровая модель ученика: текущий уровень, цели, слабые места, стиль обучения, предпочтения. |
| `learning_content` | Learning Content Model (LCM): topics, lessons, competencies, exercise templates, common mistakes, learning objectives. |
| `learning_graph` | Зависимости между компетенциями, prerequisite-граф, graph operations. |
| `learning_engine` | "Мозг" приложения: readiness, daily mission, маршруты, повторение, рекомендации. |
| `grammar` | Грамматический домен: темы, упражнения, мастерство, AI-объяснения ошибок. |
| `vocabulary` | Слова, личный словарь, прогресс слов, spaced repetition. |
| `study_sessions` | Learning Session: цель, sequence, результаты, замыкание обратной связи. |
| `learning_analytics` | Ошибки, мастерство, слабые навыки, статистика, история. |
| `progress` | Агрегация аналитики для dashboard, achievements, история. |
| `recommendation` | Рекомендации контента: темы, книги, фильмы, упражнения (thin MVP). |
| `ai` | AI Provider Abstraction, AI Orchestrator, prompts, cache. |
| `notifications` | Напоминания, streak (later). |

### 5.2 Module Boundaries

Каждый модуль содержит:

```
module_name/
  ├── domain/          # entities, value objects, domain services
  ├── application/     # use cases, DTOs, service layer
  ├── infrastructure/  # repositories, external clients, ORM models
  ├── api/             # FastAPI routers, request/response schemas
  └── tests/           # unit and integration tests
```

### 5.3 Codebase Root

```
ai-english-journey/
├── backend/
│   ├── aej/                    # root package
│   │   ├── main.py             # FastAPI app factory
│   │   ├── config.py           # settings, env vars
│   │   ├── dependencies.py     # DI container
│   │   └── modules/            # domain modules
│   │       ├── users/
│   │       ├── student_model/
│   │       ├── learning_content/
│   │       ├── learning_graph/
│   │       ├── learning_engine/
│   │       ├── grammar/
│   │       ├── vocabulary/
│   │       ├── study_sessions/
│   │       ├── learning_analytics/
│   │       ├── progress/
│   │       ├── recommendation/
│   │       ├── ai/
│   │       └── notifications/
│   ├── alembic/                # migrations
│   ├── tests/                  # e2e, integration
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/                # Next.js App Router
│   │   ├── components/
│   │   ├── features/           # feature-based modules
│   │   ├── lib/                # api client, utils
│   │   └── stores/             # state management
│   ├── public/
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
├── docker-compose.prod.yml
├── .github/
│   └── workflows/
│       ├── ci-backend.yml
│       └── ci-frontend.yml
└── docs/
    └── superpowers/
        └── specs/
            └── 2026-07-25-ai-english-journey-design.md
```

---

## 6. Domain Model (DDD)

### 6.1 Core Entities

**Competency is the center of the model.**

Всё обучение строится вокруг Competency:

```
Lesson
    │
    ▼
Competency
    │
    ▼
Exercise Template
    │
    ▼
Learning Evidence
    │
    ▼
CompetencyProgress (Mastery, Confidence, Retention, State)
```

#### 6.1.1 User

```
User
├── id: UUID
├── email: str (unique)
├── hashed_password: str
├── is_active: bool
├── is_verified: bool
├── role: Enum [student, admin, teacher, content_editor]
├── created_at: datetime
└── updated_at: datetime
```

#### 6.1.2 StudentModel

Центральная цифровая модель ученика.

```
StudentModel
├── id: UUID
├── user_id: UUID
├── current_level: CEFRLevel (A1, A2, B1, B2, C1)
├── target_level: CEFRLevel
├── target_exam: Optional[IELTS, TOEFL, FCE, CAE]
├── native_language: str ("ru")
├── daily_goal_minutes: int
├── learning_style: LearningStyle
├── weak_skill_areas: List[SkillArea]
├── strong_skill_areas: List[SkillArea]
├── active_competencies: List[CompetencyProgress]
├── created_at: datetime
└── updated_at: datetime
```

#### 6.1.3 Competency

Универсальная единица знания/навыка.

```
Competency
├── id: UUID
├── code: str (unique, e.g., "grammar.present_simple.questions")
├── title: str
├── description: str
├── skill_area: Enum [grammar, vocabulary, reading, listening, writing, speaking]
├── cefr_level: CEFRLevel
├── parent_id: Optional[UUID]          # для иерархии
├── prerequisites: List[Competency]
├── related_competencies: List[Competency]
├── learning_objectives: List[str]
├── common_mistakes: List[MistakePattern]
├── recommended_vocabulary: List[Word]
├── mastery_criteria: MasteryCriteria
├── pedagogy_strategy: StrategyRef
└── metadata: JSON
```

#### 6.1.4 CompetencyProgress (Learning State Model)

```
CompetencyProgress
├── id: UUID
├── student_id: UUID
├── competency_id: UUID
├── mastery_score: int (0–100)
├── confidence: int (0–100)
├── retention: int (0–100)
├── state: Enum [
│       not_started,
│       introduced,
│       practicing,
│       confident,
│       mastered,
│       retained,
│       needs_review
│   ]
├── mistake_count: int
├── mistake_patterns: List[MistakePatternRef]
├── evidence_count: int
├── last_practiced: Optional[datetime]
├── next_review: Optional[datetime]
├── introduced_at: Optional[datetime]
├── mastered_at: Optional[datetime]
├── created_at: datetime
└── updated_at: datetime
```

**Readiness rule example:**

```
mastery_score > 80
AND confidence > 70
AND retention > 60
AND all_prerequisites_completed
→ Ready for next competency
```

### 6.2 Value Objects

#### 6.2.1 MasteryCriteria

```
MasteryCriteria
├── min_mastery_score: int
├── min_confidence: int
├── min_retention: int
├── required_evidence_types: List[EvidenceType]
├── min_evidence_count: int
└── max_mistake_ratio: float
```

#### 6.2.2 LearningEvidence

```
LearningEvidence
├── id: UUID
├── student_id: UUID
├── competency_id: UUID
├── evidence_type: Enum [
│       exercise,
│       writing,
│       speaking,
│       listening,
│       reading,
│       conversation
│   ]
├── correctness: float (0–1)
├── confidence: float (0–1)
├── difficulty: int
├── source_session_id: UUID
├── metadata: JSON
└── created_at: datetime
```

#### 6.2.3 MistakePattern

```
MistakePattern
├── id: UUID
├── competency_id: UUID
├── rule: str
├── example_wrong: str
├── example_correct: str
├── explanation: str
├── ai_prompt_hint: str
├── frequency: int
└── tags: List[str]
```

### 6.3 Aggregates

| Aggregate | Root Entity | Invariants |
|-----------|-------------|------------|
| `Student` | `User` + `StudentModel` | Один пользователь = один student model. |
| `CompetencyGraph` | `Competency` | Нет циклов в prerequisites. CEFR уровень согласован. |
| `CompetencyProgress` | `CompetencyProgress` | Состояние меняется только на основе evidence. |
| `StudySession` | `StudySession` | Сессия имеет цель, sequence и результат. |
| `VocabularyItem` | `VocabularyItem` | Повторение по spaced repetition schedule. |

---

## 7. Learning Content Model (LCM)

### 7.1 Knowledge Layer (Data in PostgreSQL)

```
Topic
├── id
├── code
├── title
├── cefr_level
├── skill_area
├── description
├── prerequisites
├── learning_objectives
├── estimated_minutes
└── order_index

Lesson
├── id
├── topic_id
├── code
├── title
├── cefr_level
├── competencies: List[Competency]
├── vocabulary: List[WordRef]
├── exercise_templates: List[ExerciseTemplate]
├── common_mistakes: List[MistakePattern]
├── success_criteria
└── pedagogy_strategy: StrategyRef

Competency (see 5.1.3)

ExerciseTemplate
├── id
├── lesson_id
├── type: Enum [fill_blank, multiple_choice, sentence_building, transformation, matching, free_response]
├── difficulty: int
├── grammar_target: Optional[str]
├── vocabulary_topic: Optional[str]
├── generator_params: JSON
├── evaluation_rules: JSON
└── pedagogy_stage: Enum [explain, recognize, practice, produce, review]

Word
├── id
├── word
├── cefr_level
├── transcription
├── part_of_speech
├── translations: JSON
├── definitions: List[str]
├── examples: List[str]
├── collocations: List[str]
├── topic_tags: List[str]
└── frequency_band
```

### 7.2 Pedagogy Layer (Code)

```
PedagogyStrategy (abstract)
├── get_stages() -> List[PedagogyStage]
├── get_exercise_template_for_stage(stage) -> ExerciseTemplate
└── evaluate_evidence(evidence) -> CompetencyUpdate

PresentSimpleStrategy
├── Stage 1: Explain
├── Stage 2: Recognize
├── Stage 3: Fill Blank
├── Stage 4: Sentence Building
├── Stage 5: Speaking Prompt
└── Stage 6: Review
```

### 7.3 Generation Layer (AI Service)

AI используется только для:

- генерации примеров по шаблону;
- объяснения ошибки с учётом mistake pattern;
- адаптации объяснения под student model;
- генерации персонализированного speaking/writing prompt (later).

**AI не используется для:**

- определения учебной программы;
- spaced repetition;
- оценки readiness;
- формирования daily mission.

---

## 8. Learning Engine

### 8.1 Responsibilities

Learning Engine — отдельный доменный сервис. Внутри него:

- `find_introducible_competencies(student)` — какие компетенции можно ввести.
- `find_review_competencies(student)` — что нужно повторить.
- `calculate_readiness(competency_progress)` — готова ли компетенция к переходу.
- `build_daily_mission(student)` — формирование Daily Mission.
- `select_exercises(session, competencies)` — выбор упражнений для сессии.
- `update_mastery_after_session(session_result)` — обновление mastery после сессии.
- `adapt_difficulty(student)` — адаптация нагрузки.

Learning Engine — единственный модуль, который принимает учебные решения.

- Определять, какие компетенции готовы к изучению.
- Формировать Daily Mission.
- Выбирать упражнения для study session.
- Решать, когда повторять пройденный материал.
- Адаптировать нагрузку к состоянию ученика.

### 8.2 Daily Mission Algorithm

```python
def build_daily_mission(student: StudentModel) -> DailyMission:
    available_time = student.daily_goal_minutes

    # 1. Find competencies needing review (retention < threshold)
    review_items = find_review_competencies(student)

    # 2. Find next new competencies (prerequisites met, not started)
    new_items = find_introducible_competencies(student)

    # 3. Balance load based on recent performance
    difficulty = calculate_difficulty_adjustment(student)

    # 4. Mix skills: grammar + vocabulary + listening/speaking (later)
    mission = mix_activities(review_items, new_items, available_time, difficulty)

    return DailyMission(
        title=generate_mission_title(mission),
        items=mission,
        estimated_minutes=sum(item.estimated_minutes for item in mission),
    )
```

### 8.3 Study Session

```
StudySession
├── id: UUID
├── student_id: UUID
├── mission_id: UUID
├── goal: str
├── status: Enum [planned, in_progress, completed, abandoned]
├── items: List[SessionItem]
├── started_at: Optional[datetime]
├── completed_at: Optional[datetime]
├── results_summary: JSON
└── feedback: Optional[str]
```

**Session flow:**

```
Start Session
    │
    ▼
Show Goal
    │
    ▼
Grammar Item → Vocabulary Item → Listening Item → Speaking Item (later)
    │
    ▼
Daily Review
    │
    ▼
Session Summary (what improved, what needs attention)
```

---

## 9. AI Layer Design

### 9.1 Architecture

```
Application Services
        │
   AI Orchestrator
        │
 AI Provider Interface
        │
┌───────┼───────┬───────────┐
OpenAI Gemini  Claude     Ollama
```

### 9.2 AI Orchestrator

Решает:

1. Нужен ли LLM для этой задачи?
2. Какой провайдер/модель использовать?
3. Какой prompt применить?
4. Нужно ли кэшировать результат?

### 9.3 Provider Interface

```python
class AIProvider(Protocol):
    async def complete(
        self,
        prompt: Prompt,
        model: str | None = None,
        temperature: float = 0.7,
    ) -> AIResponse: ...

    def estimate_cost(self, prompt: Prompt) -> CostEstimate: ...
```

### 9.4 Prompt Management

```
ai/
  prompts/
    system/
      tutor_persona.txt
      safety_guidelines.txt
    grammar/
      explain_error.txt
      generate_examples.txt
    vocabulary/
      explain_word.txt
      generate_context.txt
    writing/
      evaluate_essay.txt
    speaking/
      evaluate_response.txt
```

### 9.5 Cost Optimization

- Кэшировать часто повторяемые запросы (Redis).
- Использовать локальные модели (Ollama) для простых задач.
- Использовать Gemini/OpenAI только для сложных объяснений.
- Логировать все AI-вызовы для анализа стоимости.

---

## 10. Database Design

### 10.1 PostgreSQL Schema

**Core Tables:**

```sql
users
  id UUID PRIMARY KEY
  email VARCHAR UNIQUE NOT NULL
  hashed_password VARCHAR NOT NULL
  is_active BOOLEAN DEFAULT TRUE
  is_verified BOOLEAN DEFAULT FALSE
  role VARCHAR DEFAULT 'student'
  created_at TIMESTAMPTZ DEFAULT NOW()
  updated_at TIMESTAMPTZ DEFAULT NOW()

refresh_tokens
  id UUID PRIMARY KEY
  user_id UUID REFERENCES users(id) ON DELETE CASCADE
  token_hash VARCHAR UNIQUE NOT NULL
  expires_at TIMESTAMPTZ NOT NULL
  created_at TIMESTAMPTZ DEFAULT NOW()

student_models
  id UUID PRIMARY KEY
  user_id UUID UNIQUE REFERENCES users(id) ON DELETE CASCADE
  current_level VARCHAR NOT NULL
  target_level VARCHAR NOT NULL
  target_exam VARCHAR
  native_language VARCHAR DEFAULT 'ru'
  daily_goal_minutes INTEGER DEFAULT 20
  learning_style JSONB DEFAULT '{}'
  weak_skill_areas VARCHAR[] DEFAULT '{}'
  strong_skill_areas VARCHAR[] DEFAULT '{}'
  created_at TIMESTAMPTZ DEFAULT NOW()
  updated_at TIMESTAMPTZ DEFAULT NOW()

competencies
  id UUID PRIMARY KEY
  code VARCHAR UNIQUE NOT NULL
  title VARCHAR NOT NULL
  description TEXT
  skill_area VARCHAR NOT NULL
  cefr_level VARCHAR NOT NULL
  parent_id UUID REFERENCES competencies(id)
  learning_objectives JSONB DEFAULT '[]'
  mastery_criteria JSONB NOT NULL
  pedagogy_strategy VARCHAR
  metadata JSONB DEFAULT '{}'
  version INTEGER DEFAULT 1
  created_at TIMESTAMPTZ DEFAULT NOW()
  updated_at TIMESTAMPTZ DEFAULT NOW()

competency_prerequisites
  competency_id UUID REFERENCES competencies(id) ON DELETE CASCADE
  prerequisite_id UUID REFERENCES competencies(id) ON DELETE CASCADE
  PRIMARY KEY (competency_id, prerequisite_id)

competency_progress
  id UUID PRIMARY KEY
  student_id UUID REFERENCES student_models(id) ON DELETE CASCADE
  competency_id UUID REFERENCES competencies(id) ON DELETE CASCADE
  UNIQUE(student_id, competency_id)
  mastery_score INTEGER DEFAULT 0
  confidence INTEGER DEFAULT 0
  retention INTEGER DEFAULT 0
  state VARCHAR DEFAULT 'not_started'
  mistake_count INTEGER DEFAULT 0
  mistake_patterns JSONB DEFAULT '[]'
  evidence_count INTEGER DEFAULT 0
  last_practiced TIMESTAMPTZ
  next_review TIMESTAMPTZ
  introduced_at TIMESTAMPTZ
  mastered_at TIMESTAMPTZ
  created_at TIMESTAMPTZ DEFAULT NOW()
  updated_at TIMESTAMPTZ DEFAULT NOW()

learning_evidence
  id UUID PRIMARY KEY
  student_id UUID REFERENCES student_models(id) ON DELETE CASCADE
  competency_id UUID REFERENCES competencies(id) ON DELETE CASCADE
  evidence_type VARCHAR NOT NULL
  correctness FLOAT
  confidence FLOAT
  difficulty INTEGER
  source_session_id UUID
  metadata JSONB DEFAULT '{}'
  created_at TIMESTAMPTZ DEFAULT NOW()

mistake_patterns
  id UUID PRIMARY KEY
  competency_id UUID REFERENCES competencies(id) ON DELETE CASCADE
  rule VARCHAR NOT NULL
  example_wrong TEXT
  example_correct TEXT
  explanation TEXT
  ai_prompt_hint TEXT
  frequency INTEGER DEFAULT 0
  tags VARCHAR[] DEFAULT '{}'

lessons
  id UUID PRIMARY KEY
  topic_id UUID REFERENCES topics(id) ON DELETE CASCADE
  code VARCHAR UNIQUE NOT NULL
  title VARCHAR NOT NULL
  cefr_level VARCHAR NOT NULL
  competencies UUID[]
  vocabulary UUID[]
  success_criteria JSONB
  pedagogy_strategy VARCHAR
  estimated_minutes INTEGER
  version INTEGER DEFAULT 1
  created_at TIMESTAMPTZ DEFAULT NOW()
  updated_at TIMESTAMPTZ DEFAULT NOW()

topics
  id UUID PRIMARY KEY
  code VARCHAR UNIQUE NOT NULL
  title VARCHAR NOT NULL
  cefr_level VARCHAR NOT NULL
  skill_area VARCHAR NOT NULL
  description TEXT
  prerequisites UUID[]
  learning_objectives JSONB DEFAULT '[]'
  estimated_minutes INTEGER
  order_index INTEGER
  version INTEGER DEFAULT 1
  created_at TIMESTAMPTZ DEFAULT NOW()
  updated_at TIMESTAMPTZ DEFAULT NOW()

exercise_templates
  id UUID PRIMARY KEY
  lesson_id UUID REFERENCES lessons(id) ON DELETE CASCADE
  type VARCHAR NOT NULL
  difficulty INTEGER
  grammar_target VARCHAR
  vocabulary_topic VARCHAR
  generator_params JSONB
  evaluation_rules JSONB
  pedagogy_stage VARCHAR
  version INTEGER DEFAULT 1
  created_at TIMESTAMPTZ DEFAULT NOW()
  updated_at TIMESTAMPTZ DEFAULT NOW()

vocabulary_items
  id UUID PRIMARY KEY
  student_id UUID REFERENCES student_models(id) ON DELETE CASCADE
  word_id UUID REFERENCES words(id) ON DELETE CASCADE
  UNIQUE(student_id, word_id)
  mastery_score INTEGER DEFAULT 0
  confidence INTEGER DEFAULT 0
  retention INTEGER DEFAULT 0
  state VARCHAR DEFAULT 'not_started'
  review_count INTEGER DEFAULT 0
  next_review TIMESTAMPTZ
  last_reviewed TIMESTAMPTZ
  created_at TIMESTAMPTZ DEFAULT NOW()
  updated_at TIMESTAMPTZ DEFAULT NOW()

words
  id UUID PRIMARY KEY
  word VARCHAR NOT NULL
  cefr_level VARCHAR
  transcription VARCHAR
  part_of_speech VARCHAR
  translations JSONB
  definitions JSONB
  examples JSONB
  collocations JSONB
  topic_tags VARCHAR[]
  frequency_band VARCHAR
  version INTEGER DEFAULT 1
  created_at TIMESTAMPTZ DEFAULT NOW()
  updated_at TIMESTAMPTZ DEFAULT NOW()

study_sessions
  id UUID PRIMARY KEY
  student_id UUID REFERENCES student_models(id) ON DELETE CASCADE
  mission_id UUID
  goal VARCHAR NOT NULL
  status VARCHAR DEFAULT 'planned'
  items JSONB DEFAULT '[]'
  started_at TIMESTAMPTZ
  completed_at TIMESTAMPTZ
  results_summary JSONB DEFAULT '{}'
  feedback TEXT
  created_at TIMESTAMPTZ DEFAULT NOW()
  updated_at TIMESTAMPTZ DEFAULT NOW()

ai_calls
  id UUID PRIMARY KEY
  student_id UUID REFERENCES student_models(id) ON DELETE SET NULL
  provider VARCHAR NOT NULL
  model VARCHAR NOT NULL
  prompt_type VARCHAR NOT NULL
  tokens_input INTEGER
  tokens_output INTEGER
  cost_estimate DECIMAL
  cached BOOLEAN DEFAULT FALSE
  duration_ms INTEGER
  created_at TIMESTAMPTZ DEFAULT NOW()

learning_events
  id UUID PRIMARY KEY
  student_id UUID REFERENCES student_models(id) ON DELETE CASCADE
  event_type VARCHAR NOT NULL
  competency_id UUID REFERENCES competencies(id) ON DELETE SET NULL
  lesson_id UUID REFERENCES lessons(id) ON DELETE SET NULL
  word_id UUID REFERENCES words(id) ON DELETE SET NULL
  session_id UUID REFERENCES study_sessions(id) ON DELETE SET NULL
  payload JSONB DEFAULT '{}'
  created_at TIMESTAMPTZ DEFAULT NOW()

content_versions
  id UUID PRIMARY KEY
  content_type VARCHAR NOT NULL        # competency, lesson, topic, exercise_template, word
  content_id UUID NOT NULL
  version INTEGER NOT NULL
  data JSONB NOT NULL
  changed_by VARCHAR
  created_at TIMESTAMPTZ DEFAULT NOW()
```

### 10.2 Redis Usage

- JWT blacklist (logout).
- Refresh token rotation metadata.
- Cache daily mission.
- Cache competency graph fragments.
- Rate limiting for AI calls.
- Session state for active study sessions.

---

## 11. Frontend Architecture

### 11.1 Philosophy

> **"One Click to Learn"**

Открытие приложения → Daily Mission → Start. Максимум один клик до начала обучения.

### 11.2 Main Screens

```
Home (Daily Mission)
Journey (visual roadmap A1 → C1 → IELTS)
Library (structured knowledge base)
Progress (skills, streak, analytics)
Profile (settings, goals, student model)
```

### 11.3 Feature-Based Structure

```
frontend/src/features/
  ├── daily-mission/
  ├── journey/
  ├── library/
  ├── progress/
  ├── study-session/
  ├── vocabulary/
  ├── grammar/
  ├── auth/
  └── ai-chat/
```

### 11.4 Key UX Patterns

- **Daily Learning Loop**: главный экран = готовый план на сегодня.
- **Continuous Flow**: после задания автоматически ведём к следующему.
- **Minimal Navigation**: 5 основных разделов.
- **Session Summary**: что улучшилось, что требует внимания.
- **Mobile First + PWA later**.

---

## 12. User Flows

### 12.1 Onboarding

```
Open App
    │
    ▼
Register / Login
    │
    ▼
Placement Test (short, A1–A2 focused)
    │
    ▼
Set Daily Goal (15/20/30/40 min)
    │
    ▼
Set Target (B2 / C1 / IELTS)
    │
    ▼
Initialize Student Model
    │
    ▼
Home → Daily Mission
```

### 12.2 Daily Learning Loop

```
Open App
    │
    ▼
Home shows Today's Mission
    │
    ▼
[Start Learning]
    │
    ▼
Grammar Item → Vocabulary Item → Review
    │
    ▼
Session Summary
    │
    ▼
Update Student Model
```

### 12.3 Error Correction Flow

```
User makes mistake
    │
    ▼
System classifies mistake pattern
    │
    ▼
Update CompetencyProgress
    │
    ▼
AI explains error using mistake pattern + student model
    │
    ▼
Generate follow-up exercise targeting weak point
    │
    ▼
Schedule review in spaced repetition
```

### 12.4 Review Flow

```
Learning Engine detects retention < threshold
    │
    ▼
Include competency in Daily Mission
    │
    ▼
Generate review exercise
    │
    ▼
Update retention and confidence
```

---

## 13. API Surface (High-Level)

### 13.1 Auth

```
POST   /api/v1/auth/register
POST   /api/v1/auth/login
POST   /api/v1/auth/refresh
POST   /api/v1/auth/logout
```

### 13.2 Daily Mission

```
GET    /api/v1/daily-mission              # today's mission
POST   /api/v1/daily-mission/{id}/start
POST   /api/v1/daily-mission/{id}/complete
```

### 13.3 Study Sessions

```
POST   /api/v1/sessions                   # create session
GET    /api/v1/sessions/{id}
POST   /api/v1/sessions/{id}/start
POST   /api/v1/sessions/{id}/items/{item_id}/submit
POST   /api/v1/sessions/{id}/complete
```

### 13.4 Competencies & Progress

```
GET    /api/v1/competencies               # all competencies
GET    /api/v1/competencies/{id}
GET    /api/v1/progress                   # summary
GET    /api/v1/progress/competencies
GET    /api/v1/student-model
PATCH  /api/v1/student-model
```

### 13.5 Vocabulary

```
GET    /api/v1/vocabulary
POST   /api/v1/vocabulary/{word_id}/review
GET    /api/v1/vocabulary/review-queue
```

### 13.6 AI

```
POST   /api/v1/ai/explain-error
POST   /api/v1/ai/generate-examples
POST   /api/v1/ai/adapt-explanation
```

---

## 14. DevOps & Infrastructure

### 14.1 Local Development

```bash
# Start everything
docker-compose up --build

# Backend only
cd backend && uvicorn aej.main:app --reload

# Frontend only
cd frontend && npm run dev
```

### 14.2 Docker Compose Services

```yaml
services:
  postgres:
    image: postgres:16
  redis:
    image: redis:7-alpine
  backend:
    build: ./backend
  frontend:
    build: ./frontend
  nginx:          # later, for production-like setup
```

### 14.3 CI/CD

GitHub Actions:

- `ci-backend.yml`: lint (ruff), type check (mypy), tests (pytest), coverage.
- `ci-frontend.yml`: lint (ESLint), type check (tsc), tests (Vitest), build.

### 14.4 Testing Strategy

| Level | Tools | Scope |
|-------|-------|-------|
| Unit | pytest, Vitest | domain logic, services, components |
| Integration | pytest + TestClient | API endpoints, repositories |
| E2E | Playwright | critical user flows |

---

## 15. Security & Privacy

- Пароли хэшируются Argon2id.
- JWT access token: короткоживущий (15–30 мин).
- Refresh token: длительный, rotatable, хранится хэшом в БД.
- Все эндпоинты (кроме auth) требуют авторизации.
- User Context изолирует данные.
- AI calls логируются, но не хранят персональные данные в prompt без необходимости.
- Никаких API-ключей в коде — только env vars.

---

## 16. MVP Scope

### 16.1 In Scope

- Регистрация / логин (email + password, JWT + refresh).
- Student Model (уровень, цель, daily goal).
- Learning Content Model для A1–A2 (topics, lessons, competencies, templates).
- Learning Graph (prerequisites).
- Learning Engine (daily mission, readiness, review).
- Grammar домен (упражнения, объяснения, анализ ошибок).
- Vocabulary (личный словарь, spaced repetition).
- Error Tracking / Mistake Patterns.
- Study Sessions (sequence, summary).
- Progress Dashboard.
- AI Provider Abstraction + базовый Orchestrator.
- AI-объяснения ошибок и генерация примеров.

### 16.2 Out of Scope (Later Phases)

- OAuth (Google/GitHub).
- Email verification.
- Listening Coach (audio materials).
- Reading Coach (books integration).
- Writing Coach (essay evaluation).
- Speaking Coach (voice, pronunciation).
- IELTS-specific modules.
- PWA / push notifications.
- Recommendations (books, films).
- Admin / Teacher roles.
- Multi-tenant features.

---

## 17. Development Roadmap

### Phase 0: Foundation (2–3 weeks)

- Проектная структура, Docker, CI/CD.
- Auth: регистрация, логин, JWT, refresh tokens.
- Базовые сущности User, StudentModel.
- PostgreSQL + SQLAlchemy + Alembic.
- Первые миграции.

### Phase 0.5: Learning Content (2–3 weeks)

**Критически важная фаза.** До написания большинства API создаём:

- A1 curriculum: topics, lessons, competencies.
- Learning Graph: prerequisites для A1.
- Exercise Templates для базовых типов.
- Mastery Criteria для первых компетенций.
- Mistake Patterns для типичных ошибок русскоязычных учеников.
- Seed data и миграции для контента.

Цель: иметь реальный контент для проверки архитектуры.

### Phase 1: Learning Core (3–4 weeks)

- Learning Content Model.
- Competency, Topic, Lesson, ExerciseTemplate.
- Learning Graph (prerequisites).
- Learning Engine (readiness, daily mission).
- Study Sessions.

### Phase 2: Grammar & Vocabulary (3–4 weeks)

- Grammar домен.
- Exercise engine (fill_blank, multiple_choice, sentence_building).
- Vocabulary items, spaced repetition.
- Error Tracking, Mistake Patterns.
- AI explain-error + generate-examples.

### Phase 3: Frontend & Daily Loop (3–4 weeks)

- Next.js проект.
- Home (Daily Mission).
- Journey Map.
- Library.
- Progress.
- Study Session UI.
- Связь с backend.

### Phase 4: Polish & Analytics (2–3 weeks)

- Progress Dashboard.
- Session Summary.
- Learning Analytics.
- Покрытие тестами.
- Документация.

### Phase 1.5: Content Expansion (2–3 weeks)

- Добавление A2 curriculum.
- Расширение Learning Graph.
- Новые Mistake Patterns.
- Проверка методики на реальном обучении.

### Phase 5+: Advanced Modules (после MVP)

- Listening Coach.
- Reading Coach.
- Writing Coach.
- Speaking Coach.
- IELTS Preparation.
- PWA.
- Recommendations.

---

## 18. Engineering Standards

### 18.1 Backend

- Python 3.12+
- FastAPI + Pydantic v2
- SQLAlchemy 2.0 (async)
- Alembic migrations
- pytest + factory-boy
- ruff + mypy
- Dependency injection через `dependency-injector` или чистые functions

### 18.2 Frontend

- Next.js 14+ (App Router)
- TypeScript (strict)
- Tailwind CSS
- Zustand или React Context для state
- React Query (TanStack Query) для server state
- Vitest + React Testing Library

### 18.3 Code Quality

- Pre-commit hooks.
- Type checking обязателен.
- Unit tests для domain logic.
- Integration tests для API.
- Coverage > 70% на MVP.

### 18.4 Documentation

- README с запуском.
- ADR (Architecture Decision Records) для крупных решений.
- OpenAPI автоматически из FastAPI.

---

## 19. Open Questions / Decisions Log

| # | Question | Decision | Date |
|---|----------|----------|------|
| 1 | Architecture style | Modular Monolith | 2026-07-25 |
| 2 | LLM provider | AI Provider Abstraction + configurable providers | 2026-07-25 |
| 3 | Learning content source | Learning Content Model (LCM) + pedagogical strategies | 2026-07-25 |
| 4 | Frontend approach | Next.js web app, mobile-first, PWA later | 2026-07-25 |
| 5 | Auth strategy | Single-user experience, multi-user architecture | 2026-07-25 |
| 6 | Mastery model | Mastery score + Confidence + Retention + State | 2026-07-25 |
| 7 | Learning content storage | Knowledge in DB + Pedagogy in code + Generation via AI | 2026-07-25 |
| 8 | Domain language | Ubiquitous Language documented | 2026-07-25 |
| 9 | Mastery model | Competency-centered with Learning Evidence | 2026-07-25 |
| 10 | Content versioning | version + content_versions table | 2026-07-25 |

---

## 20. Next Steps

1. Утвердить данный Technical Specification.
2. Создать implementation plan (writing-plans skill).
3. Начать Phase 0: foundation + auth.
4. Не писать production-код до утверждения плана.

---

## 21. Progress as Read Model

```
Learning Engine
        │
        ▼
Learning Analytics
        │
        ▼
Progress Projection Service
        │
        ▼
Progress Dashboard (read-only)
```

`progress` модуль:
- не вычисляет mastery самостоятельно;
- запрашивает агрегированные данные у `learning_analytics`;
- проецирует их в форму для UI;
- не хранит собственную "истину" о прогрессе.

---

## 22. Recommendation as Suggestion Layer

```
Learning Engine
        │
        ▼
Recommendation Service
        │
        ▼
Suggestions (books, films, topics, extra exercises)
```

`recommendation` модуль:
- генерирует предложения на основе Student Model и истории;
- никогда не принимает учебных решений самостоятельно;
- Learning Engine может использовать рекомендации как входные данные, но остаётся единственным принимающим решения.

---

## Appendix A: Glossary

- **CEFR** — Common European Framework of Reference for Languages.
- **Competency** — единица знания или навыка (grammar topic, vocabulary set, speaking skill).
- **LCM** — Learning Content Model, структурированная доменная модель образовательного контента.
- **AI Orchestrator** — компонент, выбирающий провайдера, модель и prompt для задачи.
- **Daily Mission** — персональный план обучения на день.
- **Study Session** — единица обучения с целью и последовательностью заданий.
- **Student Model** — цифровая модель ученика, используемая для персонализации.
- **Learning Event** — телеметрия обучения для анализа эффективности.
- **Read Model** — проекция данных только для отображения.
