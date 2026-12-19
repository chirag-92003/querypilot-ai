
# QueryPilot

### Agentic AI Platform for Secure Enterprise Database Operations

QueryPilot is a full-stack agentic AI application that enables users to interact with enterprise relational databases using natural language.

The platform eliminates the need for non-technical users to manually write SQL queries by providing an intelligent conversational interface for retrieving information and performing controlled database operations.

QueryPilot combines LangChain agents, LLM-powered tool calling, role-based access control, human-in-the-loop approval, asynchronous database operations, and conversation state management to enable secure and controlled enterprise data management.

The current implementation focuses on employee, department, and project management, with an architecture designed to support additional business domains.

---

## Features

### Agentic AI

- Natural language interaction with relational databases.
- LLM-powered reasoning and tool selection using LangChain.
- Dedicated tools for specific business operations.
- Context-aware conversations.
- Multi-step agent execution.
- Agent recursion limits to control excessive execution.
- Runtime context injection into agent tools.
- Natural language responses based on database results.

### Employee Management

- Retrieve personal employee information.
- View team members with optional role filtering.
- Search employees by name.
- Retrieve reporting manager details.
- Add new employee records.
- Update employee names and roles.
- Assign employees to departments.
- Assign employees to projects.
- Retrieve employees assigned to projects.

### Project and Department Management

- List available projects and departments.
- Search projects and departments by name.
- Paginated retrieval of database records.
- Business rule validation for employee assignments.
- Department assignment prerequisite for project allocation.
- Clarification of ambiguous employee, project, and department searches.

### Security and Access Control

- JWT-based authentication.
- Role-based access control (RBAC).
- Admin, Manager, and Employee access roles.
- Resource-level authorization.
- Authenticated user context injection into agent tools.
- Backend-controlled database operations.
- SQL query validation for supported SQL-based operations.
- Restricted access to unauthorized employee records.
- Human approval for designated database modifications.

### Human-in-the-Loop (HITL)

- Human-in-the-loop middleware using LangChain.
- Interrupt agent execution before designated sensitive operations.
- Display pending SQL queries for user review.
- Approve or reject requested modifications.
- Resume agent execution using interrupt identifiers.
- Retrieve interrupted execution state from saved checkpoints.
- Prevent rejected operations from being automatically retried.

### Conversation and State Management

- User-specific conversation threads.
- Checkpoint-based agent state management.
- In-memory checkpoint storage using InMemorySaver.
- Database-backed conversation history.
- Context-aware follow-up requests.
- Conversation history retrieval when checkpoints are unavailable.
- Per-user asynchronous execution locks.
- Concurrent request processing across different users.

### Frontend

- Responsive Angular chat interface.
- Expandable agent execution steps.
- Tool call and tool result visualization.
- Interactive approval and rejection cards.
- SQL query previews.
- Approval status indicators.
- Loading and execution status indicators.
- JWT authentication interceptor.
- Error handling and notifications.
- Restricted chat input during pending approvals.

---

## Technology Stack

| Layer | Technology |
|-------|------------|
| Frontend | Angular, TypeScript, HTML, CSS |
| Reactive Programming | RxJS, Angular Signals |
| Backend | Python, FastAPI |
| AI Framework | LangChain |
| Agent Orchestration | LangChain Agents |
| Human-in-the-Loop | LangChain HITL Middleware |
| Database | PostgreSQL |
| ORM | Async SQLAlchemy |
| Database Driver | AsyncPG |
| Database Migrations | Alembic |
| Authentication | JWT, OAuth2 |
| State Management | InMemorySaver |
| Concurrency | AsyncIO |
| API Communication | REST API |
| Version Control | Git, GitHub |

---

## System Architecture

```mermaid
flowchart TD
    U[User] --> UI[Angular Frontend]
    UI --> API[FastAPI REST API]

    API --> AUTH[Authentication and Authorization]
    AUTH --> SERVICE[Agent Service Layer]

    SERVICE --> LOCK[Per-User AsyncIO Lock]
    LOCK --> AGENT[LangChain AI Agent]

    AGENT <--> LLM[Large Language Model]
    AGENT <--> STATE[Agent Checkpoint Storage]

    AGENT --> ROUTER{Tool Selection}

    ROUTER --> READ[Read Operations]
    ROUTER --> WRITE[Write Operations]

    WRITE --> HITL{Approval Required?}

    HITL -->|Yes| INTERRUPT[Save State and Interrupt]
    INTERRUPT --> APPROVAL[User Approval Interface]

    APPROVAL -->|Approve| RESUME[Resume Agent Execution]
    APPROVAL -->|Reject| REJECT[Reject Operation]

    RESUME --> VALIDATE[Backend Validation]
    HITL -->|No| VALIDATE

    READ --> VALIDATE

    VALIDATE --> ORM[Async SQLAlchemy]
    ORM --> DB[(PostgreSQL)]

    DB --> RESULT[Tool Result]
    RESULT --> AGENT

    REJECT --> AGENT

    AGENT --> RESPONSE[Agent Response]
    RESPONSE --> UI
```

---

## Agent Execution Workflow

1. The user submits a natural language request.
2. The Angular frontend sends the request to the FastAPI backend.
3. The backend authenticates the user and retrieves their access context.
4. A per-user asynchronous lock prevents overlapping agent executions within the same application process.
5. The agent retrieves the existing conversation state.
6. The LangChain agent processes the request using the LLM.
7. The LLM selects the appropriate business-specific tools.
8. If approval is required, execution is interrupted and the checkpoint is preserved.
9. The user reviews and approves or rejects the requested operation.
10. The agent resumes execution using the saved checkpoint.
11. The selected tools perform backend authorization and input validation.
12. Authorized database operations are executed using asynchronous SQLAlchemy.
13. Tool results are returned to the agent.
14. The agent generates a natural language response.
15. The frontend displays the response and execution steps.

---

## Available Agent Tools

QueryPilot uses dedicated tools for specific business requirements rather than relying entirely on unrestricted SQL generation.

### Employee Tools

| Tool | Description |
|------|-------------|
| `get_my_details` | Retrieve the authenticated user's employee details |
| `list_my_team` | Retrieve team members with optional role filtering |
| `get_employee_by_name` | Search employees by name |
| `get_my_manager` | Retrieve reporting manager information |
| `add_employee` | Create an employee record |
| `update_employee` | Update supported employee attributes |

### Project Tools

| Tool | Description |
|------|-------------|
| `assign_employee_to_project` | Assign an employee to a project |
| `list_employees_in_project` | Retrieve employees assigned to a project |
| `get_project_by_name` | Retrieve project details by name |
| `list_projects` | Retrieve paginated project records |

### Department Tools

| Tool | Description |
|------|-------------|
| `assign_employee_to_department` | Assign an employee to a department |
| `get_department_by_name` | Retrieve department details by name |
| `list_departments` | Retrieve paginated department records |

Tool execution depends on the authenticated user's permissions and applicable business rules.

### Benefits of Business-Specific Tools

- Reduce unrestricted SQL generation.
- Provide clearly defined tool parameters.
- Reduce ambiguity during tool selection.
- Enforce business rules at the backend level.
- Restrict operations to supported functionality.
- Improve maintainability and extensibility.
- Separate LLM reasoning from database execution.

---

## Human-in-the-Loop (HITL)

QueryPilot incorporates human oversight into designated sensitive database operations using LangChain's human-in-the-loop middleware.

Instead of immediately executing an operation that requires approval, the agent interrupts its execution and returns the pending operation details to the frontend.

The user can review the operation and explicitly approve or reject it.

### Approval Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Angular Frontend
    participant B as FastAPI Backend
    participant A as LangChain Agent
    participant D as PostgreSQL

    U->>F: Update employee role
    F->>B: Submit prompt
    B->>A: Invoke agent

    A->>A: Select update tool
    A->>A: Save checkpoint and interrupt

    A-->>B: Approval required
    B-->>F: Interrupt ID and operation details
    F-->>U: Display approval card

    alt User approves
        U->>F: Approve
        F->>B: Interrupt ID and decision
        B->>A: Validate and resume
        A->>A: Validate authorization and arguments
        A->>D: Execute authorized operation
        D-->>A: Operation result
        A-->>B: Final response
        B-->>F: Display result
    else User rejects
        U->>F: Reject
        F->>B: Interrupt ID and decision
        B->>A: Resume with rejection
        A-->>B: Rejection response
        B-->>F: Display result
    end
```

### Approval Mechanism

- Each pending interruption is associated with an interrupt identifier.
- The frontend submits the interrupt identifier and approval decision.
- The backend validates the pending interruption.
- The original operation is retrieved from the saved checkpoint.
- The frontend cannot replace the original SQL query through the approval request.
- Backend authorization and validation still apply after approval.
- Rejected operations must not be automatically retried or bypassed.

Not every database modification requires human approval. Business-specific tools can execute directly when their operations are permitted by the applicable authorization and validation rules.

Approval authorizes an execution attempt. It does not guarantee that the database operation succeeds.

---

## Database Design

QueryPilot uses PostgreSQL as its relational database and SQLAlchemy for asynchronous database interactions.

### Core Entities

| Entity | Description |
|--------|-------------|
| Users | Authentication credentials and application access roles |
| Employees | Employee profiles and reporting relationships |
| Departments | Organizational departments |
| Projects | Enterprise projects and client information |
| Chat History | User conversation records |

### Entity Relationships

```mermaid
erDiagram
    USERS ||--o| EMPLOYEES : associated_with
    USERS ||--o{ CHAT_HISTORY : maintains
    EMPLOYEES o|--o{ EMPLOYEES : manages
    DEPARTMENTS o|--o{ EMPLOYEES : contains
    PROJECTS o|--o{ EMPLOYEES : assigned_to
```

- A user can be associated with an employee profile.
- A manager can supervise multiple employees.
- A department can contain multiple employees.
- A project can contain multiple employees.
- An employee can belong to a department.
- An employee can be assigned to a project.
- A user can have multiple conversation history records.

### Business Rules

- Only authorized users can perform employee modifications.
- Managers can perform operations within their permitted employee scope.
- Employees must belong to a department before project assignment.
- Employee, project, and department identifiers must be validated.
- Ambiguous search results require user clarification.
- Database modifications must respect authorization and integrity constraints.
- The agent must not invent employee emails, project IDs, or department IDs.

---

## Security Architecture

QueryPilot follows a layered security approach in which the LLM is not treated as a trusted authorization authority.

Authentication, authorization, business rule validation, and database execution are handled by the backend.

```mermaid
flowchart TD
    A[User Request] --> B[JWT Authentication]
    B --> C[Role-Based Authorization]
    C --> D[Authenticated Agent Context]
    D --> E[LangChain Tool Selection]

    E --> F{Approval Required?}

    F -->|Yes| G[Human Approval]
    F -->|No| H[Tool-Level Authorization]

    G -->|Approved| H
    G -->|Rejected| R[Reject Operation]

    H --> I[Resource-Level Validation]
    I --> J[Business Rule Validation]
    J --> K[Database Operation]
    K --> L[Database Constraints]
```

### Authentication

- JWT-based authentication.
- OAuth2 bearer token authentication.
- Access token validation.
- Token expiration handling.
- Unauthorized request rejection.

### Role-Based Access Control

The application supports three access roles:

| Role | Description |
|------|-------------|
| Admin | Administrative operations and user access management |
| Manager | Employee and team management operations within the permitted scope |
| Employee | Access to permitted personal and organizational information |

### Runtime Context Injection

Authenticated user information is passed to agent tools through LangChain's runtime context.

The context contains information such as:

- Authenticated user ID.
- Application access role.

This allows tools to enforce authorization without relying on the LLM to generate or determine the user's identity.

### Security Principles

- User identity is derived from authenticated backend context.
- The LLM cannot independently grant access permissions.
- Authentication and authorization are enforced by the backend.
- Tools validate permissions before executing database operations.
- Database operations are restricted to supported business requirements.
- Designated sensitive operations require explicit user approval.
- Approval requests are associated with saved execution checkpoints.
- Rejected operations must not be bypassed.
- Credentials and secrets must not be exposed to the LLM.
- The frontend is not treated as a trusted authorization layer.

---

## Concurrency Management

QueryPilot uses asynchronous request processing to support concurrent users.

Per-user AsyncIO locks serialize agent execution for the same user within a single application process while allowing requests from different users to execute concurrently.

```mermaid
flowchart LR
    U1[User 1] --> L1[User 1 Lock]
    U2[User 2] --> L2[User 2 Lock]
    U3[User 3] --> L3[User 3 Lock]

    L1 --> A1[Agent Execution]
    L2 --> A2[Agent Execution]
    L3 --> A3[Agent Execution]

    A1 --> DB[(PostgreSQL)]
    A2 --> DB
    A3 --> DB
```

### Benefits

- Prevent overlapping agent executions for the same user.
- Reduce concurrent checkpoint modification conflicts within a process.
- Allow different users to interact with the application concurrently.
- Serialize chat and approval-resume requests for the same user.
- Support asynchronous database and LLM operations.

### Limitations

AsyncIO locks are local to the application process and do not coordinate execution across multiple backend workers.

Multi-process deployments require shared checkpoint storage and cross-process coordination.

---

## Conversation State Management

QueryPilot uses checkpoint-based state management to maintain agent execution state.

Each user is associated with a dedicated conversation thread identified by their authenticated user ID.

### State Management Features

- User-specific conversation threads.
- In-memory checkpoint storage using `InMemorySaver`.
- Retrieval of existing conversation state.
- Database-backed conversation history.
- Context-aware follow-up requests.
- Preservation of interrupted agent execution.
- Resumption of pending human approval requests.

### Conversation History Retrieval

When an existing checkpoint is available, the agent uses its saved conversation state and processes the new user message.

When no checkpoint is available, previously stored conversation history can be retrieved from PostgreSQL.

```mermaid
flowchart TD
    A[New User Message] --> B[Retrieve Agent Checkpoint]
    B --> C{Checkpoint Available?}

    C -->|Yes| D[Use Existing Conversation State]
    C -->|No| E[Retrieve Chat History from PostgreSQL]

    D --> F[Process New Message]
    E --> F

    F --> G[LangChain Agent]
    G --> H[Generate Response]
    H --> I[Store Conversation History]
```

In-memory checkpoints are lost when the backend process restarts. Database-backed chat history preserves previous conversations but cannot independently restore interrupted execution state.

Persistent checkpoint storage is planned as a future enhancement.

---

## Pagination and Context Management

Database listing operations use pagination to limit the number of records retrieved during individual tool calls.

Pagination helps reduce:

- Large database responses.
- Unnecessary LLM context consumption.
- Token usage.
- Excessive response sizes.

The agent can retrieve additional pages based on the user's request.

Agent recursion limits are used to control excessive execution and reduce the risk of unbounded agent loops.

---

## Example Prompts

### Employee Operations

```text
Show my details.

Who is my reporting manager?

List all employees in my team.

Find the employee named Rahul.

Show all developers in my team.

Add an employee named Rahul with the email
rahul@example.com and the role Developer.

Update Rahul's role to Senior Developer.
```

### Project Operations

```text
List available projects.

Show the next page of projects.

Find the Cloud Migration project.

Assign Rahul to the Cloud Migration project.

Show employees assigned to the Enterprise
Resource Planning project.
```

### Department Operations

```text
List all departments.

Find the Finance department.

Assign Rahul to the Finance department.
```

### Multi-Step Operations

```text
Find Rahul and show his employee details.

Assign Rahul to the IT department and then
assign him to the Cloud Migration project.

Find the Cloud Migration project and list
the employees assigned to it.
```

The agent resolves the required identifiers using the available tools before attempting the requested operations.

If multiple matching records are found, the agent asks the user for clarification.

---

## Getting Started

### Prerequisites

Ensure the following are installed:

- Python
- Node.js
- npm
- PostgreSQL
- Git

Access to a supported LLM provider is also required.

### Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/querypilot-ai.git

cd querypilot-ai
```

---

## Backend Setup

### 1. Navigate to the Backend Directory

```bash
cd backend
```

### 2. Create a Virtual Environment

```bash
python -m venv myvenv
```

### 3. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\myvenv\Scripts\Activate.ps1
```

Windows Command Prompt:

```cmd
myvenv\Scripts\activate.bat
```

Linux or macOS:

```bash
source myvenv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the backend directory.

Example configuration:

```env
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/querypilot

SECRET_KEY=your_secure_secret_key

ALGORITHM=HS256
```

Configure the required LLM provider credentials and model settings according to the backend configuration.

Environment variable names must match those used by the application.

Never commit the `.env` file or sensitive credentials to version control.

### 6. Configure PostgreSQL

Create a PostgreSQL database for the application.

```sql
CREATE DATABASE querypilot;
```

Ensure the database connection URL contains the correct database name, username, password, host, and port.

### 7. Apply Database Migrations

```bash
alembic upgrade head
```

Initialize the required seed data and user accounts according to the backend configuration.

### 8. Start the Backend

```bash
uvicorn main:app --reload
```

The backend will be available at:

```text
http://localhost:8000
```

### API Documentation

FastAPI Swagger UI:

```text
http://localhost:8000/docs
```

ReDoc:

```text
http://localhost:8000/redoc
```

---

## Frontend Setup

### 1. Navigate to the Frontend Directory

Open another terminal from the project root.

```bash
cd frontend
```

### 2. Install Dependencies

```bash
npm install
```

### 3. Configure the Backend API URL

Ensure the frontend API configuration points to the running FastAPI backend.

Example:

```typescript
export const API_URL = 'http://localhost:8000';
```

### 4. Start the Angular Application

```bash
ng serve
```

The frontend will be available at:

```text
http://localhost:4200
```

Ensure the backend is running before submitting requests through the frontend.

---

## API Integration

### Submit a Chat Request

```http
POST /sql/chat
```

Headers:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request body:

```json
{
  "prompt": "Show my details"
}
```

The backend returns the agent response and execution steps.

### Human Approval Request

When an operation requires approval, the backend returns an interrupt identifier and the pending operation details.

The frontend submits the user's decision to the configured approval endpoint.

Request body:

```json
{
  "interrupt_id": "interrupt_identifier",
  "decision": "approve"
}
```

Supported decisions:

- `approve`
- `reject`

The original operation is retrieved from the saved agent checkpoint.

### Authentication

Authenticated API requests use JWT access tokens.

The Angular HTTP interceptor attaches the access token to outgoing authenticated requests.

The backend validates the token and enforces the applicable access permissions.

---

## Frontend Design

The Angular frontend provides a conversational interface for interacting with the AI agent.

### Chat Interface

- User and agent message bubbles.
- Natural language input.
- Suggested prompts.
- Expandable execution steps.
- Tool arguments and result previews.
- Loading animations.
- Error messages and notifications.
- Responsive layout.

### Approval Interface

- Dedicated approval cards.
- SQL query previews.
- Operation parameter visualization.
- Approve and Reject buttons.
- Pending approval indicators.
- Approval and rejection status indicators.
- Disabled chat input while an approval is pending.

The approval interface allows users to review designated sensitive operations before execution.

---

## Design Decisions

| Decision | Reason |
|----------|--------|
| LangChain Agents | Enable LLM-powered reasoning, tool selection, and execution |
| Business-specific tools | Reduce unrestricted SQL generation and improve execution control |
| Human-in-the-loop middleware | Provide human oversight of designated sensitive operations |
| PostgreSQL | Provide relational integrity and transaction support |
| Async SQLAlchemy | Support asynchronous database interactions |
| JWT authentication | Authenticate users across API requests |
| Backend authorization | Prevent the LLM from controlling access permissions |
| Runtime context injection | Provide tools with authenticated user identity and access role |
| Pagination | Limit database retrieval and LLM context consumption |
| Agent recursion limits | Control excessive agent execution |
| Per-user AsyncIO locks | Prevent overlapping agent executions for the same user within a process |
| InMemorySaver | Simplify checkpoint management during development |
| Chat history storage | Preserve conversation history independently of in-memory checkpoints |
| Alembic | Maintain version-controlled database schema migrations |
| Angular Signals | Manage reactive frontend state |
| Dedicated approval interface | Allow users to review and control sensitive operations |

---

## Future Enhancements

### Agent Optimization

- Dynamic tool routing for optimized tool selection.
- Duplicate tool call detection.
- Automated agent evaluation.
- Performance benchmarking.
- Token usage and execution cost monitoring.
- Streaming agent responses using Server-Sent Events (SSE).

### Reliability and Scalability

- Persistent PostgreSQL-backed checkpoint storage.
- Distributed execution locks using Redis.
- Pending approval recovery after page refresh.
- Operation status reconciliation after network failures.
- Idempotency support for sensitive database modifications.
- Improved conversation context management.

### Security and Observability

- Structured application logging.
- Automatic log rotation.
- Comprehensive database audit trails.
- Execution latency monitoring.
- Additional security hardening.

### Deployment and Testing

- Docker-based containerization.
- CI/CD pipeline integration.
- Automated unit testing.
- Integration testing.
- Agent evaluation test suites.
- Production deployment configuration.

### Business Functionality

- Support for additional enterprise business domains.
- Advanced employee and project management operations.
- Analytics and reporting capabilities.
- Integration with external enterprise systems.

---

## Current Limitations

- In-memory checkpoints are lost when the backend process restarts.
- Per-user AsyncIO locks do not coordinate across multiple worker processes.
- Pending approval state is not automatically restored after a frontend page refresh.
- Network failures during approval submission may require operation status verification.
- LLM-generated responses may contain inaccuracies.
- Supported database operations are limited to the available tools.
- Production deployment requires additional security hardening, persistence, testing, and monitoring.

---

## Project Objectives

QueryPilot demonstrates the practical implementation of agentic AI within enterprise applications, with an emphasis on:

- Secure AI-driven database interaction.
- Natural language interfaces for non-technical users.
- Controlled and reliable tool execution.
- Stateful agent orchestration using LangChain.
- Human oversight of sensitive operations.
- Enterprise authentication and authorization.
- Business rule enforcement.
- Asynchronous database operations.
- Concurrent user request management.
- Full-stack application development.

The architecture is designed to be extensible beyond employee management and can be adapted to additional enterprise business domains.

---

## Author

**Chirag Mahesh**

Software Developer | Full-Stack Development | Agentic AI

---

**QueryPilot — Natural Language. Intelligent Actions. Secure Execution.**
