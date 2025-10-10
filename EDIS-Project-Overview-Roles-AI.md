## EDIS Microservices — Project Overview, Roles & Responsibilities, and AI Plan

Version: 1.0  
Date: 2025-10-10

---

### 1) Project Overview

EDIS (Education Information System) is a modular, microservices-based platform for K–12/HE institutions. It streamlines academic administration, teaching workflows, student/parent engagement, and embeds data-driven AI capabilities.

- Architectural style: Microservices + API Gateway + Service Discovery
- Core services (Spring Boot): `admin-service`, `teacher-service`, `student-service`, `parent-service`
- AI service (Flask, scikit-learn, pandas): `ai-service`
- Platform runtime: Docker Compose (local), with planned Kubernetes support
- Cross-cutting: Central API Gateway (Spring Cloud Gateway), Eureka-based discovery, centralized logging/metrics, CORS, rate limiting, and security hardening (JWT in roadmap)

Key goals:
- Independent development, deployment, and scaling of services
- Clear service ownership and well-defined APIs/contracts
- Observable system with metrics, logs, traces
- Extensible AI layer for predictive insights and recommendations

---

### 2) High-Level Architecture

- Service Discovery: `edis-discovery` (Eureka Server, port 8761)
- API Gateway: `edis-gateway` (Spring Cloud Gateway, port 8080)
  - Routes:
    - `/admin/**` → `lb://admin-service`
    - `/teacher/**` → `lb://teacher-service`
    - `/student/**` → `lb://student-service`
    - `/parent/**` → `lb://parent-service`
    - `/ai/**` → `http://ai-service:5000` (direct in Docker network)
- Data stores: Per-service databases (TBD per module); shared analytics store for AI (read-only export)
- Frontend: Minimal UI for health checks and demo calls (gateway proxied)
- Security: Gateway-layer auth (JWT planned), service-to-service via internal network

Non-functional requirements (initial):
- Availability: 99.5% (local dev scope), scale to 99.9% in prod
- Latency: p50 < 200ms per request at gateway under nominal load
- Observability: Basic logs + health endpoints now; metrics/traces in roadmap

---

### 3) Roles & Responsibilities

Product & Delivery
- Product Owner: Define vision, prioritize backlog, accept releases
- Project Manager/Scrum Master: Sprint planning, risk/issue management, stakeholder comms

Architecture & Engineering
- Tech Lead / Software Architect: Own architecture, cross-service design, standards, reviews
- Backend Engineer (Java/Spring): Build and maintain `admin/teacher/student/parent` services; API design; data access; tests
- Backend Engineer (Python/AI): Build `ai-service`; model training/inference; data pipelines; tests
- Frontend Engineer (React or similar): Implement UI; gateway integration; CORS; auth flows (later)
- DevOps / SRE: CI/CD, containerization, environments, observability, scaling, cost
- QA / Test Engineer: Test strategy, automated tests (API/UI), performance and regression testing
- Data Engineer (optional/when needed): Data ingestion, feature store, dataset governance
- Security Engineer (shared/part-time): Threat modeling, secrets, dependency and image scanning, compliance

Governance
- RACI summary (selected):
  - Architecture decisions: A/R = Tech Lead; C = Dev/QA/DevOps; I = PO/PM
  - Release to environments: A/R = DevOps; C = QA; I = PO/PM
  - Data governance/PII: A/R = Security + Data Eng; C = PO/Legal; I = Eng

---

### 4) AI Plan (Components, Endpoints, and Roadmap)

Purpose: Deliver predictive and assistive features that enhance student outcomes and operational efficiency, while ensuring data privacy and fairness.

Initial AI Use Cases
- Student Risk Prediction: Predict likelihood of academic risk for proactive interventions
- Resource Recommendation: Recommend study materials/resources based on course and performance
- Basic Sentiment Triage (optional): Flag concerning tones in feedback to assist counselors

AI Service (Flask) — Components
- Libraries: scikit-learn, pandas, numpy, joblib
- Structure:
  - `training/` — data loading, preprocessing, model training, evaluation, persistence
  - `inference/` — feature extraction, model loading, prediction endpoints
  - `models/` — versioned model artifacts (`.joblib`)
  - `schemas/` — pydantic/dataclass request/response validation (optional)
- Configuration:
  - Environment vars for model path, thresholds, and feature flags
  - Logging at INFO; structured JSON logs in roadmap

API Endpoints (via Gateway prefix `/ai`)
- GET `/ai/health`
  - Response: `{ "status": "ok", "model_version": "v1" }`
- POST `/ai/predict-risk`
  - Request (JSON example):
    ```json
    {
      "student_id": "S12345",
      "features": {
        "attendance_rate": 0.86,
        "avg_grade": 78.2,
        "late_assignments": 3,
        "course_load": 5,
        "extracurricular_hours": 2
      }
    }
    ```
  - Response (JSON):
    ```json
    {
      "student_id": "S12345",
      "risk_score": 0.72,
      "risk_label": "high",
      "explanations": {"top_features": ["avg_grade", "attendance_rate"]},
      "model_version": "v1"
    }
    ```
- POST `/ai/recommend-resources`
  - Request (JSON): `{ "course_id": "C101", "topics": ["algebra", "functions"], "limit": 5 }`
  - Response: `{ "resources": [{"id": "R1", "title": "Algebra Basics", "url": "https://..."}], "model_version": "v1" }`
- POST `/ai/train` (protected; dev-only initially)
  - Triggers training with current dataset snapshot; returns metrics and artifact version

Data & Training Pipeline
- Data sources: Exports from domain services (grades, attendance, assignments), LMS/VLE logs
- Pipeline steps:
  1. Extract: Pull anonymized snapshots to staging
  2. Validate: Schema checks, null handling, range checks
  3. Transform: Feature engineering (e.g., rolling averages, engagement signals)
  4. Split: Train/validation/test with stratification
  5. Train: Baselines (Logistic Regression), tree models (Random Forest/Gradient Boosting)
  6. Evaluate: AUC, F1, calibration; fairness checks across key cohorts
  7. Register: Save artifact with metadata (`model_version`, metrics)
  8. Deploy: Hot-reload or rolling update `ai-service` with new artifact

Security & Privacy
- PII minimization: Pass only necessary features; hash IDs for training
- Access control: Gateway-enforced auth (JWT planned), service-level allow lists
- Auditability: Log requests (hashed IDs), model version, decision metadata

Observability
- Metrics: Request latency, error rate, throughput; model prediction distributions
- Traces: Gateway → service spans (roadmap)
- Drift monitoring: Feature and prediction drift alerts (roadmap)

Roadmap (Next 2–3 Sprints)
- Sprint 1: Wire `/ai/health`, `/ai/predict-risk` with baseline LR; add gateway route; basic unit tests
- Sprint 2: Add `/ai/recommend-resources`; training CLI + `/ai/train`; persist v1 model
- Sprint 3: JWT auth at gateway; model registry metadata; fairness report export; add dashboards

---

### 5) Dependencies & Environments (Initial)

- Runtime: Python 3.10+, Java 17+, Docker 24+
- AI deps: `scikit-learn`, `pandas`, `numpy`, `joblib`
- Spring deps: Spring Boot, Spring Cloud (Gateway, Eureka), Actuator
- Local dev: `docker compose up` to run all services (gateway: 8080, discovery: 8761)

---

### 6) Open Questions / Assumptions

- Authentication: JWT via gateway is planned; roles/permissions TBD with PO
- Data governance: Source-of-truth for student data; PII handling policy; DPA compliance
- Persistence: Per-service DB selection (PostgreSQL suggested); migrations via Flyway/Liquibase
- Frontend framework: React suggested; minimal health-check UI first, then auth flows

---

### 7) Appendix — Sample Contract (Non-binding Draft)

- Gateway exposes `/admin/**`, `/teacher/**`, `/student/**`, `/parent/**`, `/ai/**`
- Services register to Eureka with `spring.application.name` matching route IDs
- AI responses include `model_version` for traceability
