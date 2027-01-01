# **AXP — Deep Semantic Architecture Synthesis**

AXP can be understood as a **multi-service AI-agent execution platform** designed to coordinate agents, manage their execution environments, connect language models, preserve context, and expose operational capabilities through a unified system.

Its central architectural idea is separating the responsibilities of an AI agent platform into independent services while maintaining a coordinated execution lifecycle.

## **1. Core architecture**

The available project context identifies these principal components:

**AXP Platform**

Unified application and orchestration environment

**Gateway**

Entry point and request routing

**Control Plane**

Central orchestration and management

**LLM Gateway**

Language-model connectivity

**Web**

React, TypeScript and TanStack interface

**Python Agent Runtime**

Agent execution environment

**Memory**

Persistent agent context

**Forge**

Platform subsystem

**Remote / Relay**

Remote and relay capabilities

The architecture separates three important concerns:

- **Control:** deciding what should execute and coordinating system operations.
- **Execution:** providing the runtime in which agents perform work.
- **Infrastructure:** supplying model access, memory, communication, and observability.

This separation is valuable because agent orchestration and agent execution have different lifecycle, security, and scaling requirements.

## **2. Persistent agent execution**

One of the most important architectural characteristics is the persistent runtime model.

The available description indicates that each agent can have a persistent runtime container.

Its lifecycle can be represented as:

Agent requestRestore runtime snapshotInitialize environmentInstall or load pluginsResume Codex threadProcess commandssequentiallyMore commands?Save runtime snapshotPersistent agent stateYesNo

This is fundamentally different from treating every request as a new stateless inference call.

**Why it matters:**

1. Agents can retain execution continuity.
2. Runtime state can survive between requests.
3. Plugins and tools can be restored as part of the environment.
4. Existing Codex threads can be resumed.
5. Sequential command processing provides a more controlled execution model.

Snapshot restoration and persistence introduce operational requirements: snapshot consistency, recovery handling, environment versioning, and isolation between agents. These are architectural implications, not verified implementation details.

## **3. Memory architecture**

The identified memory technology includes:

- `mem0`
- PostgreSQL
- `pgvector`

This suggests a persistent semantic-memory architecture.

Agent interactionMemory processingMem0Embedding generationPostgreSQL + pgvectorSemantic retrievalAgent context

The important distinction is between **runtime persistence** and **semantic memory**:

| Capability        | Purpose                                           |
| ----------------- | ------------------------------------------------- |
| Runtime snapshots | Preserve execution environment state              |
| Agent threads     | Preserve conversational or task continuity        |
| Semantic memory   | Retrieve relevant information across interactions |
| PostgreSQL        | Persistent structured storage                     |
| pgvector          | Vector-based similarity retrieval                 |

These mechanisms complement each other; they should not be treated as interchangeable.

## **4. Observability**

The identified observability stack is:

- OpenTelemetry
- OpenObserve

OpenTelemetry provides instrumentation and telemetry collection. OpenObserve provides an observability destination for investigating operational behavior.

For an agent platform, useful telemetry includes:

- Request lifecycle and latency.
- Agent execution duration.
- Model-provider requests and failures.
- Runtime restoration failures.
- Tool invocation results.
- Memory retrieval performance.
- Inter-service communication errors.

A key architectural requirement is correlating a request across the Gateway, Control Plane, LLM Gateway, and Agent Runtime using trace context.

## **5. Database migration**

One concrete migration identified in the project context is:

```plaintext
apps/control-plane/internal/store/migrations/
└── 0004_drop_api_idempotency.sql
```

It removes the `api_idempotency` database structure.

This is an important database-contract change. Removing an idempotency mechanism can affect duplicate-request protection, retry behavior, and API consistency.

The migration's existence alone does not establish whether equivalent protection exists elsewhere. That would require inspecting the actual migration and associated request-handling code.

## **6. Architectural interpretation**

The platform can be interpreted through five layers:

| Layer         | Components                                 | Responsibility                  |
| ------------- | ------------------------------------------ | ------------------------------- |
| Interface     | Web                                        | User interaction                |
| Access        | Gateway                                    | Request entry and routing       |
| Orchestration | Control Plane                              | Coordination and management     |
| Intelligence  | LLM Gateway, Memory                        | Model and context services      |
| Execution     | Python Agent Runtime, Forge, Remote, Relay | Agent and supporting operations |

This is a conceptual grouping of the named components, not a verified dependency diagram.

## **7. Important engineering questions**

A deeper technical evaluation should establish:

1. **Agent isolation:** Can one agent access another agent's runtime, credentials, files, or memory?
2. **Snapshot integrity:** Are snapshots versioned, validated, and recoverable?
3. **Execution reliability:** What happens when an agent crashes during command processing?
4. **Concurrency:** How are simultaneous requests to the same agent serialized?
5. **Model abstraction:** Does the LLM Gateway normalize provider interfaces and failures?
6. **Memory governance:** How are memory retention, deletion, and access boundaries enforced?
7. **Distributed tracing:** Can one execution be followed across every service?
8. **API consistency:** What replaces any guarantees previously provided by `api_idempotency`?

## **8. Overall assessment**

AXP's defining architectural characteristic is its combination of **persistent agent execution, centralized orchestration, model connectivity, and long-lived memory**.

The persistent runtime is particularly significant: it moves the platform beyond a conventional chat interface into an environment capable of maintaining agent execution state and resuming work.

The architecture also has an important distinction from a conventional monolithic AI application: its components can evolve independently, but that increases the need for explicit service contracts, distributed tracing, failure recovery, and security boundaries.

**Evidence limitation:** This synthesis uses the architecture details available from the earlier discussion. I do not currently have the complete original Chinese README text available to verify every command, configuration variable, endpoint, deployment instruction, or service dependency. I have therefore kept those details out rather than inventing them.

> The next meaningful technical step would be a complete **AXP architecture and implementation audit**, mapping each service to its actual source code, interfaces, dependencies, lifecycle, and verification status.&#x20;
