<!-- docs-standard: v1 -->
# Conditional Documentation Guide

Read only the docs whose conditions match the task in hand. Do not read everything. For current operations, prefer the maintained guides over archives and deployment snapshots.

## Conditional Documentation

- README.md
  - Conditions:
    - When first learning what CBass does or locating its main components
    - When looking up prerequisites, local startup, or service-status commands

- CLAUDE.md
  - Conditions:
    - When checking repo constraints, educational goals, or environment conventions
    - When looking up known n8n or Flowise MCP limitations

- AGENTS.md
  - Conditions:
    - When starting in a harness that loads AGENTS.md and needs the canonical rules

- GEMINI.md
  - Conditions:
    - When starting in Gemini and looking for the canonical rules

- ai_docs/README.md
  - Conditions:
    - When looking up official documentation for services, frameworks, and tools used by CBass

- specs/README.md
  - Conditions:
    - When naming or placing a proposal or in-progress spec

- app_docs/README.md
  - Conditions:
    - When naming or placing documentation of an implemented feature

- .omp/prompts/prime-cbass.md
  - Conditions:
    - When priming CBass or checking its focus-area read lists

- .omp/prompts/conditional_docs.md
  - Conditions:
    - When choosing which project docs are relevant to the current task

- CHANGELOG.md
  - Conditions:
    - When tracing when a documented behavior or deployment fix changed

- dashboard/README.md
  - Conditions:
    - When starting the dashboard dev server outside the stack or finding upstream Next.js resources

- docs/architecture/diagrams.md
  - Conditions:
    - When checking topology, request flow, or routing diagrams after an architecture change

- docs/architecture/networking.md
  - Conditions:
    - When changing container DNS, published ports, or public versus private connectivity

- docs/architecture/overview.md
  - Conditions:
    - When tracing the chat or RAG path or understanding services and Compose layers

- docs/architecture/README.md
  - Conditions:
    - When locating the system overview, diagrams, or networking guide

- docs/archive/DEPLOYMENT.md
  - Conditions:
    - When auditing the original VPS prerequisites and setup; do not use for a new install

- docs/archive/DEPLOYMENT_2STAGE.md
  - Conditions:
    - When reconstructing the old two-stage Supabase initialization; do not use for a new install

- docs/archive/DEPLOYMENT_GUIDE.md
  - Conditions:
    - When reconstructing the earlier DNS-first deployment instructions; do not use for a new install

- docs/archive/DEPLOYMENT_GUIDE_CORRECTED.md
  - Conditions:
    - When tracing why a historical deployment switched to the Python launcher

- docs/archive/DEPLOYMENT_IP_ONLY.md
  - Conditions:
    - When reproducing the historical IP-only deployment for an audit, not configuring a current VPS

- docs/archive/README.md
  - Conditions:
    - When identifying the maintained replacement for a deprecated deployment document

- docs/archive/SESSION_LOG_2026-01-12.md
  - Conditions:
    - When tracing setup choices recorded in the January 2026 session

- docs/archive/vps_instructions.md
  - Conditions:
    - When reviewing the historical OpenCode-driven server setup, not deploying the current stack

- docs/cbass-architecture-diagram.md
  - Conditions:
    - When comparing the original topology and data-flow diagrams against the maintained architecture docs

- docs/cbass-architecture-map.md
  - Conditions:
    - When explaining the system to a student using the teaching-oriented architecture map

- docs/cbass-credentials.md
  - Conditions:
    - When auditing the existence of the historical credential reference; do not copy or expose values

- docs/cbass-dashboard-plan.md
  - Conditions:
    - When tracing the original dashboard implementation and design choices

- docs/cbass-deployment-status.md
  - Conditions:
    - When comparing documented current configuration against a historical deployed service snapshot

- docs/cbass-final-summary.md
  - Conditions:
    - When tracing what was included in the original VPS rollout, not checking current health

- docs/CONTRIBUTING_DOCS.md
  - Conditions:
    - When changing Compose, routing, launcher, or service behavior and updating its corresponding docs

- docs/DASHBOARD_REFERENCE.md
  - Conditions:
    - When changing dashboard routes, service cards, health checks, authentication, or its container build

- docs/deployment/dns-ssl.md
  - Conditions:
    - When provisioning DNS, troubleshooting certificates, or changing Caddy hostnames

- docs/deployment/local-dev.md
  - Conditions:
    - When setting up Docker and CBass locally or choosing container versus host Ollama

- docs/deployment/README.md
  - Conditions:
    - When deciding between local development and VPS production deployment

- docs/deployment/vps-setup.md
  - Conditions:
    - When provisioning or updating a VPS deployment in public mode

- docs/getting-started/biology-projects.md
  - Conditions:
    - When choosing an educational example such as literature discovery or a study assistant

- docs/getting-started/first-workflow.md
  - Conditions:
    - When building and running a first n8n workflow

- docs/getting-started/quick-start.md
  - Conditions:
    - When bringing up the stack for the first time and opening its services

- docs/getting-started/README.md
  - Conditions:
    - When choosing the first-run tutorial or a learner's next activity

- docs/kind-foraging-crab.md
  - Conditions:
    - When revisiting the Bass Lab research brief and its proposed research topics

- docs/LLM_MODELS_GUIDE.md
  - Conditions:
    - When selecting an Ollama model for the VPS or estimating hardware and memory needs

- docs/n8n-mcp-credential-tools.md
  - Conditions:
    - When changing the n8n MCP fork's credential tooling or checking public API limitations

- docs/OAUTH_SETUP_GUIDE.md
  - Conditions:
    - When configuring application OAuth and callback URLs for workflow integrations

- docs/operations/backup-restore.md
  - Conditions:
    - When protecting or restoring Compose volumes, databases, and workflow data

- docs/operations/common-tasks.md
  - Conditions:
    - When starting or stopping services, following logs, or updating a container

- docs/operations/README.md
  - Conditions:
    - When deciding which maintenance or troubleshooting runbook applies to a running stack

- docs/operations/security.md
  - Conditions:
    - When reviewing public deployment hardening, authentication, and network exposure

- docs/operations/troubleshooting.md
  - Conditions:
    - When diagnosing startup, routing, service health, or workflow connectivity problems

- docs/README.md
  - Conditions:
    - When choosing the maintained entry point for setup, deployment, services, architecture, or operations

- docs/services/caddy.md
  - Conditions:
    - When configuring reverse proxy routes, domain TLS, or upload limits

- docs/services/flowise-enhanced-mcp.md
  - Conditions:
    - When using or changing MCP chatflow construction, validation, wrapping, or import tools

- docs/services/flowise.md
  - Conditions:
    - When setting up Flowise, importing chatflows, or configuring models and custom tools

- docs/services/kali.md
  - Conditions:
    - When configuring authorized browser desktop access or troubleshooting its connectivity

- docs/services/langfuse.md
  - Conditions:
    - When configuring model traces or operating Langfuse and its storage dependencies

- docs/services/n8n.md
  - Conditions:
    - When configuring n8n, webhooks, workflow imports, or database credentials

- docs/services/neo4j.md
  - Conditions:
    - When configuring Neo4j authentication, Browser or Bolt access, or knowledge graph storage

- docs/services/ollama.md
  - Conditions:
    - When choosing model or GPU settings, especially native Ollama on Apple Silicon

- docs/services/open-webui.md
  - Conditions:
    - When configuring chat models, local Ollama, or the Open WebUI to n8n function

- docs/services/qdrant.md
  - Conditions:
    - When configuring vector collections, embeddings, or Qdrant connectivity

- docs/services/README.md
  - Conditions:
    - When finding a service's role, internal port, URL, or dedicated page

- docs/services/searxng.md
  - Conditions:
    - When changing search engine settings or diagnosing the SearXNG service

- docs/services/supabase.md
  - Conditions:
    - When configuring self-hosted Postgres, auth, storage, or Supabase API access

- docs/templates/runbook.md
  - Conditions:
    - When drafting an operational procedure with prerequisites and verification steps

- docs/templates/service.md
  - Conditions:
    - When documenting a service's dependencies, configuration, or operations

- docs/VIDEO_LANDING_PAGE_PLAN.md
  - Conditions:
    - When tracing the planned landing page video and design alternatives before changing the implemented experience

- donna/AGENT_COORDINATION_PROTOCOL.md
  - Conditions:
    - When changing Donna agent handoffs or shared-state coordination rules

- donna/ARCHON_ACCESS_PLAN.md
  - Conditions:
    - When evaluating the proposed Donna-to-Archon access changes

- donna/prompts/1215-oversight-judge.md
  - Conditions:
    - When maintaining Donna's oversight checks and reporting responsibilities

- donna/prompts/default.md
  - Conditions:
    - When changing Donna's baseline role or communication instructions

- donna/prompts/shizzle-onboarding-coach.md
  - Conditions:
    - When changing Donna's Shizzle training role or onboarding context

- donna/SESSION-donna-setup.md
  - Conditions:
    - When reconstructing earlier Donna setup decisions rather than treating the transcript as live configuration

- flowise/README.md
  - Conditions:
    - When choosing or importing bundled Flowise tools and chatflow exports

- issues/n8n-mcp-issues.md
  - Conditions:
    - When tracing recorded n8n MCP node discovery, configuration, or credential limitations

- LICENSE
  - Conditions:
    - When checking redistribution, modification, or attribution terms for CBass

- mcp/flowise-enhanced/README.md
  - Conditions:
    - When installing the local Flowise MCP server or using its tool catalog and validation

- n8n-tool-workflows/UI Designer n8n.md
  - Conditions:
    - When revisiting the proposed planner, generator, and builder roles in the UI design pipeline

- references/FLOWISE_BEST_PRACTICES.md
  - Conditions:
    - When comparing Flowise node, memory, RAG, and production patterns against the curated upstream examples

- .claude/agents/codebase-analyst.md
  - Conditions:
    - When changing the Claude codebase analysis workflow or deliverable

- .claude/agents/dependency-analyzer/AGENT.md
  - Conditions:
    - When changing the Claude agent that maps dependencies and impact

- .claude/agents/library-researcher.md
  - Conditions:
    - When changing how the Claude library agent researches external APIs

- .claude/agents/lsp-navigator/AGENT.md
  - Conditions:
    - When changing the Claude agent for symbol definitions and references

- .claude/agents/type-checker/AGENT.md
  - Conditions:
    - When changing the Claude agent for type diagnostics and safety checks

- .claude/cbass-credentials.md
  - Conditions:
    - When auditing the legacy Claude credential reference; do not copy or expose values

- .claude/CLAUDE.md
  - Conditions:
    - When maintaining the Claude-specific LSP agents, skills, or hooks

- .claude/commands/cbass-context.md
  - Conditions:
    - When maintaining the Claude command for a short focused context snapshot

- .claude/commands/cbass-ollama.md
  - Conditions:
    - When maintaining the Claude Ollama configuration audit and sync command

- .claude/commands/investigate-issue.md
  - Conditions:
    - When maintaining the Claude command that investigates service-integration issues

- .claude/commands/onboard.md
  - Conditions:
    - When maintaining the Claude command for project onboarding

- .claude/ISSUE_TEMPLATE/bug_report.md
  - Conditions:
    - When maintaining the scaffold's bug-report template

- .claude/ISSUE_TEMPLATE/feature_request.md
  - Conditions:
    - When maintaining the scaffold's feature-request template

- .claude/LICENSE
  - Conditions:
    - When checking the license copy bundled with the older Claude scaffold

- .claude/memory/decisions.md
  - Conditions:
    - When checking recorded design rationale, such as Flowise volume persistence

- .claude/memory/project-context.md
  - Conditions:
    - When comparing earlier Claude project context with current source and docs

- .claude/memory/skill-priorities.md
  - Conditions:
    - When changing the Claude workflow for when local skills should be used

- .claude/memory/tasks.md
  - Conditions:
    - When tracing the historical Claude task list, not determining live deployment state

- .claude/README.md
  - Conditions:
    - When comparing the imported upstream stack scaffold with current CBass docs

- .claude/skills/cbass-context-v1-0-0/references/context.md
  - Conditions:
    - When looking up the context skill's service and launch reference

- .claude/skills/cbass-context-v1-0-0/SKILL.md
  - Conditions:
    - When preparing a concise CBass architecture and operations snapshot

- .claude/skills/CURSOR_SETUP.md
  - Conditions:
    - When configuring Cursor to load the repo's converted skill rules

- .claude/skills/lsp-dependency-analysis/SKILL.md
  - Conditions:
    - When tracing dependencies or assessing the impact of a symbol change

- .claude/skills/lsp-symbol-navigation/SKILL.md
  - Conditions:
    - When navigating project definitions, references, and implementations with LSP

- .claude/skills/lsp-type-safety-check/SKILL.md
  - Conditions:
    - When diagnosing or verifying types with LSP

- .claude/skills/n8n-expression-syntax-v1.0.0/COMMON_MISTAKES.md
  - Conditions:
    - When diagnosing malformed expressions or unexpected n8n variable scope using the standalone Claude skill

- .claude/skills/n8n-expression-syntax-v1.0.0/EXAMPLES.md
  - Conditions:
    - When looking up expression examples for item data, webhooks, or transformations using the standalone Claude skill

- .claude/skills/n8n-expression-syntax-v1.0.0/README.md
  - Conditions:
    - When choosing a reference for n8n expressions and variable access using the standalone Claude skill

- .claude/skills/n8n-expression-syntax-v1.0.0/SKILL.md
  - Conditions:
    - When writing or debugging expressions for n8n node parameters using the standalone Claude skill

- .claude/skills/n8n-mcp-skills-v1.0.0/LICENSE
  - Conditions:
    - When checking redistribution terms for the bundled n8n MCP skills

- .claude/skills/n8n-mcp-skills-v1.0.0/README.md
  - Conditions:
    - When maintaining the bundled n8n skills plugin or choosing an included skill

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-code-javascript/BUILTIN_FUNCTIONS.md
  - Conditions:
    - When looking up n8n JavaScript helpers in a Code node

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-code-javascript/COMMON_PATTERNS.md
  - Conditions:
    - When choosing a JavaScript transformation pattern for Code-node items

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-code-javascript/DATA_ACCESS.md
  - Conditions:
    - When reading input items or data from other nodes in JavaScript

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-code-javascript/ERROR_PATTERNS.md
  - Conditions:
    - When diagnosing JavaScript Code-node runtime or item-shape errors

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-code-javascript/README.md
  - Conditions:
    - When choosing the bundled n8n JavaScript Code-node reference for a scripting task

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-code-javascript/SKILL.md
  - Conditions:
    - When writing or reviewing JavaScript in an n8n Code node

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-code-python/COMMON_PATTERNS.md
  - Conditions:
    - When choosing a Python pattern for transforming or filtering workflow items

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-code-python/DATA_ACCESS.md
  - Conditions:
    - When reading input or upstream items in an n8n Python Code node

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-code-python/ERROR_PATTERNS.md
  - Conditions:
    - When diagnosing Python Code-node runtime or data-shape errors

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-code-python/README.md
  - Conditions:
    - When choosing the bundled Python Code-node reference for a scripting task

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-code-python/SKILL.md
  - Conditions:
    - When writing or reviewing Python in an n8n Code node

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-code-python/STANDARD_LIBRARY.md
  - Conditions:
    - When checking which standard-library utilities are available to an n8n Python node

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-expression-syntax/COMMON_MISTAKES.md
  - Conditions:
    - When diagnosing malformed expressions or unexpected n8n variable scope

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-expression-syntax/EXAMPLES.md
  - Conditions:
    - When looking up expression examples for item data, webhooks, or transformations

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-expression-syntax/README.md
  - Conditions:
    - When choosing a reference for n8n expressions and variable access

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-expression-syntax/SKILL.md
  - Conditions:
    - When writing or debugging expressions for n8n node parameters

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-mcp-tools-expert/README.md
  - Conditions:
    - When choosing a reference for n8n MCP search, validation, or workflow operations

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-mcp-tools-expert/SEARCH_GUIDE.md
  - Conditions:
    - When searching the n8n node catalog and retrieving node details

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-mcp-tools-expert/SKILL.md
  - Conditions:
    - When selecting the appropriate n8n MCP tool for a workflow task

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-mcp-tools-expert/VALIDATION_GUIDE.md
  - Conditions:
    - When using MCP validation tools to check node or workflow configuration

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-mcp-tools-expert/WORKFLOW_GUIDE.md
  - Conditions:
    - When creating or editing n8n workflows through MCP tools

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-node-configuration/DEPENDENCIES.md
  - Conditions:
    - When resolving conditionally visible n8n node parameters and their dependencies

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-node-configuration/OPERATION_PATTERNS.md
  - Conditions:
    - When matching an n8n node's resource and operation to its required configuration

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-node-configuration/README.md
  - Conditions:
    - When choosing an n8n node configuration reference

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-node-configuration/SKILL.md
  - Conditions:
    - When determining required fields for an n8n node and operation

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-validation-expert/ERROR_CATALOG.md
  - Conditions:
    - When looking up a specific n8n validation error or warning code

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-validation-expert/FALSE_POSITIVES.md
  - Conditions:
    - When checking whether an n8n validation finding is a known false positive

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-validation-expert/README.md
  - Conditions:
    - When choosing a reference for n8n validation results

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-validation-expert/SKILL.md
  - Conditions:
    - When interpreting and resolving n8n validation findings

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-workflow-patterns/ai_agent_workflow.md
  - Conditions:
    - When designing an n8n AI agent workflow with models, tools, or memory

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-workflow-patterns/database_operations.md
  - Conditions:
    - When designing an n8n workflow that reads or writes a database

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-workflow-patterns/http_api_integration.md
  - Conditions:
    - When designing n8n HTTP requests, authentication, or API pagination

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-workflow-patterns/README.md
  - Conditions:
    - When choosing an n8n workflow pattern for a new automation

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-workflow-patterns/scheduled_tasks.md
  - Conditions:
    - When designing an n8n workflow triggered on a fixed schedule

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-workflow-patterns/SKILL.md
  - Conditions:
    - When designing the structure of an n8n workflow before configuring nodes

- .claude/skills/n8n-mcp-skills-v1.0.0/skills/n8n-workflow-patterns/webhook_processing.md
  - Conditions:
    - When designing webhook intake, validation, and responses in n8n

- .claude/skills/n8n-mcp-tools-expert-v1.0.0/README.md
  - Conditions:
    - When choosing a reference for n8n MCP search, validation, or workflow operations using the standalone Claude skill

- .claude/skills/n8n-mcp-tools-expert-v1.0.0/SEARCH_GUIDE.md
  - Conditions:
    - When searching the n8n node catalog and retrieving node details using the standalone Claude skill

- .claude/skills/n8n-mcp-tools-expert-v1.0.0/SKILL.md
  - Conditions:
    - When selecting the appropriate n8n MCP tool for a workflow task using the standalone Claude skill

- .claude/skills/n8n-mcp-tools-expert-v1.0.0/VALIDATION_GUIDE.md
  - Conditions:
    - When using MCP validation tools to check node or workflow configuration using the standalone Claude skill

- .claude/skills/n8n-mcp-tools-expert-v1.0.0/WORKFLOW_GUIDE.md
  - Conditions:
    - When creating or editing n8n workflows through MCP tools using the standalone Claude skill

- .claude/skills/n8n-node-configuration-v1.0.0/DEPENDENCIES.md
  - Conditions:
    - When resolving conditionally visible n8n node parameters and their dependencies using the standalone Claude skill

- .claude/skills/n8n-node-configuration-v1.0.0/OPERATION_PATTERNS.md
  - Conditions:
    - When matching an n8n node's resource and operation to its required configuration using the standalone Claude skill

- .claude/skills/n8n-node-configuration-v1.0.0/README.md
  - Conditions:
    - When choosing an n8n node configuration reference using the standalone Claude skill

- .claude/skills/n8n-node-configuration-v1.0.0/SKILL.md
  - Conditions:
    - When determining required fields for an n8n node and operation using the standalone Claude skill

- .claude/skills/n8n-validation-expert-v1.0.0/ERROR_CATALOG.md
  - Conditions:
    - When looking up a specific n8n validation error or warning code using the standalone Claude skill

- .claude/skills/n8n-validation-expert-v1.0.0/FALSE_POSITIVES.md
  - Conditions:
    - When checking whether an n8n validation finding is a known false positive using the standalone Claude skill

- .claude/skills/n8n-validation-expert-v1.0.0/README.md
  - Conditions:
    - When choosing a reference for n8n validation results using the standalone Claude skill

- .claude/skills/n8n-validation-expert-v1.0.0/SKILL.md
  - Conditions:
    - When interpreting and resolving n8n validation findings using the standalone Claude skill

- .claude/skills/n8n-workflow-patterns-v1.0.0/ai_agent_workflow.md
  - Conditions:
    - When designing an n8n AI agent workflow with models, tools, or memory using the standalone Claude skill

- .claude/skills/n8n-workflow-patterns-v1.0.0/database_operations.md
  - Conditions:
    - When designing an n8n workflow that reads or writes a database using the standalone Claude skill

- .claude/skills/n8n-workflow-patterns-v1.0.0/http_api_integration.md
  - Conditions:
    - When designing n8n HTTP requests, authentication, or API pagination using the standalone Claude skill

- .claude/skills/n8n-workflow-patterns-v1.0.0/README.md
  - Conditions:
    - When choosing an n8n workflow pattern for a new automation using the standalone Claude skill

- .claude/skills/n8n-workflow-patterns-v1.0.0/scheduled_tasks.md
  - Conditions:
    - When designing an n8n workflow triggered on a fixed schedule using the standalone Claude skill

- .claude/skills/n8n-workflow-patterns-v1.0.0/SKILL.md
  - Conditions:
    - When designing the structure of an n8n workflow before configuring nodes using the standalone Claude skill

- .claude/skills/n8n-workflow-patterns-v1.0.0/webhook_processing.md
  - Conditions:
    - When designing webhook intake, validation, and responses in n8n using the standalone Claude skill

- .claude/skills/onboard-v1.0.0/CONTEXT.md
  - Conditions:
    - When looking up the onboarding skill's stack layout and key files

- .claude/skills/onboard-v1.0.0/SERVICES.md
  - Conditions:
    - When looking up the onboarding skill's service endpoints and roles

- .claude/skills/onboard-v1.0.0/SKILL.md
  - Conditions:
    - When maintaining or using the focused Claude onboarding workflow

- .claude/skills/README.md
  - Conditions:
    - When locating installed Claude skills or finding their setup instructions

- .github/issue_fix_prompt.md
  - Conditions:
    - When maintaining the automated GitHub issue-fix prompt

- .github/pr_review_prompt.md
  - Conditions:
    - When maintaining the automated GitHub pull request review prompt

- .github/pull_request_template.md
  - Conditions:
    - When preparing or updating a CBass pull request

- .omp/commands/prime.md
  - Conditions:
    - When diagnosing the locally installed generic prime workflow, if present
