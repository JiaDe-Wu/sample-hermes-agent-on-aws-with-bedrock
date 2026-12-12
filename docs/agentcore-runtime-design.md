# Design: Hermes Agent on Amazon Bedrock AgentCore Runtime

| | |
|---|---|
| Status | Proposal, not implemented. Implementation starts after review. |
| Date | 2026-12-13 |
| Hermes version | v1.0.2 |
| AgentCore facts | Read from the AgentCore Developer Guide and pricing page on 2026-12-13 (links at the end). Re-check before building: several features below are in Preview. |

## Goal

Offer a second deployment option next to the EC2 template: run Hermes Agent on AgentCore Runtime so that each user gets an isolated, serverless session, billed for what it uses, with no instance to patch.

Non-goals for the first version: replacing the EC2 template (it stays the default), multi-tenant admin features, and the messaging channels (they come in a later phase, see below).

## Today's EC2 deployment

One Ubuntu instance per stack runs everything Hermes needs as long-lived processes: the agent loop and its tools (terminal, files, browser), the messaging gateway (outbound WebSocket / long-polling connections to Telegram, Slack, Discord, Feishu, QQ Bot), the cron scheduler, and the state under `~/.hermes` (config, sessions, memory, skills). Access is SSM only; Bedrock is reached with the instance role.

## AgentCore Runtime facts that shape the design

| Topic | What the docs say |
|---|---|
| Isolation | Each session runs in its own microVM with isolated CPU, memory and filesystem; the microVM is terminated and memory sanitized when the session stops. |
| Session lifetime (microVM) | A session stops after 15 minutes idle (default) or 8 hours of compute lifetime (default and maximum per lifecycle). The next invoke with the same `runtimeSessionId` provisions a new microVM. |
| Background work | A session counts as active while it handles a request or reports `HealthyBusy` from `/ping`. |
| Persistence | Disk is ephemeral by default. **Session storage (Preview)** keeps a per-session directory across stop/resume; it is reset after 14 days without an invoke and when the runtime version is updated. Bring-your-own S3 / S3 Files / EFS mounts are also supported. |
| Container contract (HTTP) | Serve `POST /invocations` and `GET /ping` on port 8080, listening on `0.0.0.0`. microVM runtimes can change the port (8000–12000) and the POST path; Instances cannot. |
| Platform versions | New runtimes default to V2: start from a prepared snapshot (consistent cold starts), images up to 10 GB, active-use billing, session pinning to the caller's identity, IAM session context keys for per-session scoping. |
| CPU | ARM64 (Graviton) by default; x86_64 only on V2 in a subset of Regions. |
| Inbound auth | AWS SigV4 (IAM) or OAuth 2.0 / JWT. With SigV4, the `X-Amzn-Bedrock-AgentCore-Runtime-User-Id` header pins a session to a user on V2. |
| Instances compute type | Runs sessions on AWS-managed EC2 instances in your account through a capacity provider: sessions up to 14 days, EBS volumes that persist across stop/resume. Billed as the EC2 On-Demand rate plus a 12% management fee. |
| Price (microVM, from the pricing page example) | $0.1276 per vCPU-hour of active processing and $0.0169 per GB-hour of memory in use. |

## How Hermes fits

| Hermes part | Needs | Fit on microVM sessions |
|---|---|---|
| Agent loop + tools | CPU while thinking, a writable home, outbound HTTPS to Bedrock | Good. The official `nousresearch/hermes-agent:v1.0.2` image is published for amd64 (1.18 GB compressed) and arm64 (1.14 GB) on Docker Hub, within the 2 GB (V1) and 10 GB (V2) limits, and keeps writable state under `/opt/data`. |
| OpenAI-compatible API server | `POST /v1/chat/completions` or `/v1/responses` on port 8642, `API_SERVER_KEY`, `/health` | Good behind a small adapter that provides `/ping` and maps `/invocations` to it. |
| Messaging gateway | Always-on outbound connections | **Poor.** An idle session stops after 15 minutes and every session ends within 8 hours, so a polling or WebSocket bot cannot live inside a session. |
| Cron jobs | A clock that is always running | Poor inside a session. Needs an external scheduler (EventBridge Scheduler) that invokes the session. |
| Memory and skills (`~/.hermes`) | Durable disk | Partly. Session storage survives stop/resume but is reset on every runtime version update and after 14 idle days, so durable state also needs a copy outside the session (S3 or AgentCore Memory). |

## Options

### A. API mode on microVM sessions (recommended first step)

- One AgentCore Runtime (V2, ARM64, `PUBLIC` network mode).
- The container is the official Hermes image pinned by digest, plus a ~100-line adapter.
- Each user maps to one `runtimeSessionId`.
- Clients (a CLI script, a web app, Open WebUI) call `InvokeAgentRuntime` with SigV4. No channels yet.

- **Pros**: per-user microVM isolation, no idle compute cost, no instance to patch, session pinning.
- **Cons**: cold start on the first message after idle; state needs a sync strategy; no messaging channels or cron yet.

### B. Instances compute type

The same container on a capacity provider (EC2 managed by AgentCore), one long session per user for up to 14 days, with an EBS volume for `~/.hermes`.

- **Pros**: long sessions and real disks, closer to the EC2 model; EC2 Savings Plans apply to the compute part.
- **Cons**: costs more than the plain EC2 template (On-Demand rate +12%); sessions still restart at most every 14 days; custom port/path is not supported, so the adapter must serve 8080; still no always-on gateway.

### C. Channels through a webhook front door (phase 2 of A)

Telegram (webhook mode), Slack (Events API) and Feishu (event callbacks) can push to an HTTPS endpoint instead of the bot polling. A small Lambda function behind a Function URL or API Gateway:

1. verifies each platform's request signature;
2. maps the sender to a `runtimeSessionId` (DynamoDB);
3. calls `InvokeAgentRuntime`;
4. posts the reply back through the platform API.

EventBridge Scheduler covers cron. This adds a public endpoint (authenticated by the platforms' signatures) that the EC2 template does not have, so it needs its own security review.

### D. Keep EC2, use AgentCore tools only

Leave Hermes on EC2 and use AgentCore Code Interpreter or Browser as sandboxed tools. Hermes v1.0.2 has no AgentCore terminal backend (its backends are local, Docker, SSH, Modal, Daytona, Vercel Sandbox), so this needs an upstream backend or an MCP bridge first.

## Recommendation

Build option A as an opt-in second template, measure it, then decide on C (channels) or B (long sessions) with numbers. Keep the EC2 template as the default for anyone who wants channels today.

## Option A design

```
client (CLI / web app)
   │  SigV4 InvokeAgentRuntime(runtimeArn, runtimeSessionId = per user,
   │                           X-Amzn-Bedrock-AgentCore-Runtime-User-Id = user)
   ▼
AgentCore Runtime (V2, ARM64, microVM per session)
   └─ container: nousresearch/hermes-agent@sha256:<digest> + adapter
        adapter :8080   GET /ping           → {"status": "Healthy" | "HealthyBusy"}
                        POST /invocations   → POST http://127.0.0.1:8642/v1/responses
        hermes API server 127.0.0.1:8642 (API_SERVER_KEY random per microVM)
        HERMES_HOME on session storage (/opt/data)
   │
   ├─ Bedrock (execution role, same model parameter as the EC2 template)
   └─ S3 prefix per session (optional sync of memories/ and skills/)
```

- **Image**: `FROM nousresearch/hermes-agent@sha256:...` (the digest of the stable v1.0.2 image), add the adapter and a config with `model.provider: bedrock`, `bedrock.region`, and the `bedrock` / `anthropic` extras baked in at build time. Self-update and lazy installs stay off: the Docker image already disables on-demand installs.
- **Adapter**: forwards the prompt to the Hermes API server with `X-Hermes-Session-Key` set to the runtime session ID, streams the response back as SSE, and reports `HealthyBusy` while a turn is running so a long tool run is not counted as idle. The Hermes API server binds to `127.0.0.1` only; only the adapter listens on `0.0.0.0` inside the microVM, which has no other ingress than AgentCore.
- **State**: session storage mounted at Hermes' data directory for fast resume. Because it resets on runtime version updates, the adapter copies `memories/` and agent-created `skills/` to an S3 prefix scoped with the `aws:AgentCoreRuntimeSourceSid` context key at the end of each turn, and restores them on a fresh mount. AgentCore Memory is a later alternative.
- **Execution role**:
  - `bedrock:InvokeModel*` on the chosen model/profile ARNs;
  - `bedrock:List*` for model discovery;
  - CloudWatch Logs write for its own log group;
  - ECR pull for its repository;
  - S3 get/put limited to `${aws:AgentCoreRuntimeSourceSid}/*` under one bucket prefix.

  Nothing else.
- **Inbound auth**: SigV4 only in the first version, with the user-id header for session pinning. OAuth/JWT (for example Amazon Cognito) when a browser client is added.
- **Deployment**: a separate CloudFormation template that creates the ECR repository, execution role, S3 bucket (Block Public Access on), and the runtime (`AWS::BedrockAgentCore::Runtime` if the resource type covers all needed properties in the target Region; otherwise a documented CLI step). Image build with CodeBuild or locally for `linux/arm64`.
- **Client**: `scripts/agentcore-chat.py` (standard library + boto3) that keeps a per-user session ID and prints streamed replies.

## Cost sketch

Illustrative only. Assumes one user, 2 hours of session time per day, 10% of it CPU-active at 1 vCPU, 2 GB memory in use, 30 days, microVM prices above, Bedrock tokens excluded:

- CPU: 2 h × 10% × 1 vCPU × $0.1276 = $0.026 per day.
- Memory: 2 h × 2 GB × $0.0169 = $0.068 per day.
- Total about $2.8 per month, plus ECR storage and S3.

The EC2 template is $36–66 per month for a t3.medium (README cost table) whether it is used or not. Real numbers come from the spike below.

## Plan

1. **Spike** (no new public endpoints):
   - build the image for arm64 and create one V2 runtime in a test account;
   - measure first-message and resume latency, memory peak, and session-storage behaviour across stop/resume and a version update;
   - confirm Hermes starts cleanly from a V2 snapshot (lock files, PIDs), using a lifecycle hook if needed.
2. **Option A template** and client script, with the same verification bar as the EC2 template (cfn-lint, validate-template, a real stack test, README section).
3. **Decide** between C and B from the spike numbers and user demand; C gets its own design and security review because it adds a public webhook endpoint.

Every AWS resource creation in steps 1–2 needs the maintainer's approval first.

## Open questions

- Does `AWS::BedrockAgentCore::Runtime` in CloudFormation support session storage, platform V2 and the protocol settings in all five Launch Stack Regions? If not, which Regions?
- How much of `/opt/data` must survive a version update for Hermes to feel continuous (sessions DB, memories, skills, config)?
- Should one runtime session map to one user, or to one user plus one conversation?
- Is SigV4 enough for the first users, or is a Cognito-backed web client needed from the start?

## References

- [AgentCore Runtime: how it works](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-how-it-works.html)
- [Use isolated sessions for agents](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-sessions.html)
- [Service contract](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-service-contract.html) and [serving port and invocation path](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-configure-invocation.html)
- [File system configurations (session storage)](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-persistent-filesystems.html)
- [Runtime Instances and capacity providers](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-instances.html)
- [AgentCore pricing](https://aws.amazon.com/bedrock/agentcore/pricing/)
- Hermes Agent: [API server](https://hermes-agent.nousresearch.com/docs/user-guide/features/api-server) and [Docker](https://hermes-agent.nousresearch.com/docs/user-guide/docker)
- Sister project with a multi-tenant AgentCore design: [OpenClaw Enterprise on AgentCore](https://github.com/aws-samples/sample-OpenClaw-on-AWS-with-Bedrock/blob/main/README_ENTERPRISE.md)
