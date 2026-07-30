# RevReply Take-Home Assignment

## Overview

This project proposes a scalable event-driven architecture for an AI-powered Gmail auto-responder capable of handling multiple Gmail accounts concurrently.

Rather than focusing on implementing every possible feature, the primary goal was to design a system that is scalable, resilient, loosely coupled, and easy to evolve over time.

The solution is composed of independent services communicating asynchronously through Kafka. Each service owns a single business responsibility and its own persistence layer.

## Features

- Gmail OAuth 2.0 authentication
- Gmail Push Notifications
- AI-powered email classification
- Configurable automation rules
- Draft generation using LLMs
- Editable drafts
- Dashboard-ready read models
- Event-driven communication
- CQRS where appropriate
- Independent service databases
- Failure recovery using Dead Letter Queues

## Technology Stack

### Backend
- Python 3.12
- FastAPI
- SQLAlchemy
- PostgreSQL
- Kafka
- Docker
- JWT Authentication

### Frontend
- Next.js
- React
- TypeScript

### AI
- OpenAI (or Gemini)

> For this take-home, the Gmail API and the LLM provider are **mocked** behind clean interfaces (`GmailClient`, `LLMClient`) so the event-driven flow can be run and demoed end-to-end without real credentials. Swapping in real integrations later is a matter of adding a new implementation, not redesigning anything.

## High-Level Architecture

![Architecture diagram](./arquitetura.png)

## Service Responsibilities

### Gmail Integration

Responsible for:
- OAuth authentication
- Receiving Gmail Push Notifications
- Fetching emails
- Sending emails
- Refreshing OAuth tokens

Publishes: `email.received`

### Interest Classification

Consumes: `email.received`

Uses an LLM to classify emails into categories such as:
- Interested
- Meeting Request
- Not Interested
- Spam
- Unclear

Publishes: `classification.completed`

Owns its own database (the classification prompt template), so it can evolve independently — including, eventually, moving into its own repository — without depending on the Automation Service for its configuration. Changes made through its `PUT /prompt-template` endpoint are persisted and also published as `settings.updated` (scope `prompt_templates`), so every running instance refreshes its cache without a restart.

### Projection State Service

The Projection Service is responsible for maintaining the current state of every conversation.

Instead of exposing multiple independent events to downstream services, it consolidates them into a single source of truth.

Consumes: `classification.completed`, `draft.generated`, `draft.updated`

Publishes: `conversation.updated`

This significantly reduces coupling between services.

### Rules Engine

Contains all business decision logic.

Consumes: `conversation.updated`, `settings.updated`

Evaluates:
- email classification
- automation policies
- conversation state

Decides whether the system should: ignore / generate draft / send email

Publishes: `draft.requested`

### Automation Service

Responsible only for the rules that decide whether an email gets sent, not what gets said: Auto Reply, Business Hours, Approval Required, LLM Provider, Daily Limits. (Classification prompt templates live in the Interest Classification service itself — see above.)

Whenever settings change, it publishes `settings.updated`, allowing every Rules Engine instance to refresh its cache without restarting.

### Draft Generator

Responsible only for generating AI drafts.

Generated drafts are persisted before events are published. Kafka messages contain only references to drafts instead of the generated content itself. This approach keeps events lightweight while allowing users to edit drafts later.

Publishes: `draft.generated` (and `draft.updated` when a user edits a draft)

### Failure Management Service

Consumes every `*.fail.dlq` topic, persists the failed event for inspection, and exposes a retry endpoint that republishes it to its original topic — a single place to observe and recover from failures across all services.

### Backend for Frontend (BFF)

Provides a single API for the Dashboard.

Responsibilities include:
- Authentication (JWT)
- Aggregating service responses
- Reducing frontend complexity

## Event Flow

```
User
 -> OAuth
 -> Gmail Integration
 -> email.received
 -> Interest Classification
 -> classification.completed
 -> Projection
 -> conversation.updated
 -> Rules Engine
 -> draft.requested
 -> Draft Generator
 -> draft.generated
 -> Projection
 -> Dashboard
```

## Repository Layout

```
take-home/
  Makefile
  docker-compose.yml
  backend/
    libs/eventing/          # shared Pydantic event schemas + Kafka producer/consumer/DLQ helpers
    services/
      gmail-integration/
      interest-classification/
      projection-state/
      rules-engine/
      draft-generator/
      automation-service/
      failure-management/
      bff/
  frontend/                # Next.js dashboard
  scripts/simulate_email.sh
```

## Running locally

A `Makefile` wraps the common Docker Compose / dev commands:

```bash
make up
```

This copies `.env.example` to `.env` (if it doesn't exist yet), builds all images and starts Postgres, Kafka (KRaft mode), the 8 backend services and the Next.js dashboard at `http://localhost:3000` (login with the demo credentials in `.env`).

To trigger a full run of the event flow without real Gmail credentials:

```bash
make simulate
```

Then watch it propagate through the system:

```bash
make logs
```

Failed events (simulated or real) can be inspected and retried via the Failure Management Service:

```bash
curl http://localhost:8007/dead-letters
```

Other useful targets:

```bash
make help            # list all available targets
make ps               # container status
make health            # curl /health on every backend service
make test               # run the rules-engine pytest suite
make frontend-dev        # run the Next.js dev server locally (outside Docker)
make down                 # stop the stack
make down-v                # stop the stack and wipe Postgres/Kafka volumes
make clean                  # remove Python/Next.js build caches
```
