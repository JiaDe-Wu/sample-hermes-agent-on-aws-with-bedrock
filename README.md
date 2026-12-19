# Hermes Agent on AWS with Bedrock

> Deploy [Hermes Agent](https://github.com/NousResearch/hermes-agent) on AWS using Amazon Bedrock and native AWS services. One-click CloudFormation deployment — no API keys, no manual setup.

> 🦞 **Sister project:** Prefer a TypeScript agent with 20+ IM channels and Web UI? See **[OpenClaw on AWS with Bedrock](https://github.com/aws-samples/sample-OpenClaw-on-AWS-with-Bedrock)** — same one-click CloudFormation + Bedrock deploy, built around the most popular open-source AI assistant (396K+ stars as of 2026-12-13).

---

## ✅ Merged Upstream

Our native Bedrock provider has been merged into Hermes Agent:

| PR | Status | Description |
|----|--------|-------------|
| [#10549](https://github.com/NousResearch/hermes-agent/pull/10549) | **Merged** | Native AWS Bedrock provider via Converse API (+3,543 lines, 18 files) |
| [#21202](https://github.com/NousResearch/hermes-agent/pull/21202) | **Merged** | Preserve reasoningContent in normalized Bedrock responses |
| [#7920](https://github.com/NousResearch/hermes-agent/pull/7920) | Closed (cherry-picked into #10549) | Original PR — full implementation |
| [#11093](https://github.com/NousResearch/hermes-agent/pull/11093) | Closed (content adopted) | Docs: IAM permissions, quickstart table, config comments |

**Open PRs (pending review):**

| PR | Description |
|----|-------------|
| [#34359](https://github.com/NousResearch/hermes-agent/pull/34359) | Inherit modalities from foundation models for inference profiles |
| [#34476](https://github.com/NousResearch/hermes-agent/pull/34476) | Support `service_tier` (flex/priority) and `performanceConfig` for cost/latency control |

**Related Issues:**

| Issue | Status | Description |
|-------|--------|-------------|
| [#3863](https://github.com/NousResearch/hermes-agent/issues/3863) | Resolved | Original feature request for native Bedrock support |
| [#31322](https://github.com/NousResearch/hermes-agent/issues/31322) | Addressed by #34476 | Support `service_tier` for Bedrock (flex = 50% cost reduction) |

This deployment installs a pinned upstream release (`HermesVersion` parameter, default `v1.0.2`) with the official Hermes installer. No fork needed.

---

## What is Hermes Agent?

[Hermes Agent](https://github.com/NousResearch/hermes-agent) is an open-source, self-improving AI agent built by [Nous Research](https://nousresearch.com). 270K+ GitHub stars (as of 2026-12-13), MIT licensed. It creates skills from experience, improves them during use, and builds a persistent model of who you are across sessions.

This project is the **Hermes Agent** counterpart to our [OpenClaw on AWS with Bedrock](https://github.com/JiaDe-Wu/clawdbot-aws-bedrock) deployment (accepted into [aws-samples](https://github.com/aws-samples/sample-Moltbot-on-AWS-with-Bedrock)).

### Hermes Agent vs OpenClaw

> Star counts read on 2026-12-13. The other rows were compiled in May 2026 and have not been re-checked against Hermes v1.0 or the current OpenClaw release.

| Dimension | OpenClaw | Hermes Agent | Edge |
|-----------|----------|-------------|------|
| GitHub Stars | 396K+ | 270K+ | OpenClaw |
| Contributors (May 2026) | 2400+ | 1380+ | OpenClaw |
| Language | TypeScript / Node.js | Python | Depends |
| License | MIT | MIT | Tie |
| Architecture | Gateway-centric control plane | AIAgent self-evolving loop | Hermes |
| Learning Loop | None (static skills) | Built-in auto-learning (every 15 tasks) | Hermes |
| Skills | 700+ (manual authoring) | 692 (auto-created + manual + hub) | Tie |
| Skill Improvement | Manual editing | Auto-optimization from experience | Hermes |
| Memory System | Markdown files (MEMORY.md) | 4-layer + pluggable backends (Honcho, Mem0) | Hermes |
| User Modeling | Basic (USER.md) | Honcho dialectic modeling + USER.md | Hermes |
| IM Channels | 50+ (Feishu, WeChat, WhatsApp, LINE, etc.) | 7 (Telegram, Discord, Slack, Feishu, WhatsApp, Signal, Email) | OpenClaw |
| Terminal Backends | 2 (local, Docker) | 6 (local, Docker, SSH, Modal, Daytona, Singularity) | Hermes |
| Enterprise | Yes (admin console, permissions, audit) | No | OpenClaw |
| Security Defaults | Weak (multiple CVEs in 2026) | Strong (secure by default, prompt injection scanning) | Hermes |
| Research Tools | None | Atropos RL environments + trajectory export | Hermes |
| MCP Support | Yes (client) | Yes (client + server mode) | Hermes |
| Sub-Agents | Thread-bound sessions | Fully isolated independent agents | Hermes |
| Cron / Scheduling | Yes | Yes (with delivery to IM channels) | Tie |
| Deployment Cost | ~$5-15/month VPS | ~$5/month VPS | Hermes |

**TL;DR:** OpenClaw wins on ecosystem scale (more IM channels, bigger community). Hermes wins on intelligence (learning loop, memory, security, research tooling). Both work great on AWS Bedrock.

---

## Quick Start

### ⚡ One-Click Deploy (~8 minutes)

**Prerequisites:**
- An AWS account
- An EC2 key pair in your target region ([create one](https://console.aws.amazon.com/ec2/home#KeyPairs:))
- Bedrock model access enabled ([enable here](https://console.aws.amazon.com/bedrock/home#/modelaccess))

**3 steps:**
1. ✅ Click **"Launch Stack"** below
2. ✅ Select your EC2 key pair → click **Create Stack**
3. ✅ Wait ~8 minutes → check **Outputs** tab → connect and chat

| Region | Launch Stack |
|--------|-------------|
| **US East (Ohio)** | [![Launch Stack](https://s3.amazonaws.com/cloudformation-examples/cloudformation-launch-stack.png)](https://console.aws.amazon.com/cloudformation/home?region=us-east-2#/stacks/create/review?stackName=hermes-bedrock&templateURL=https://sharefile-jiade.s3.cn-northwest-1.amazonaws.com.cn/hermes-bedrock.yaml) |
| **US East (N. Virginia)** | [![Launch Stack](https://s3.amazonaws.com/cloudformation-examples/cloudformation-launch-stack.png)](https://console.aws.amazon.com/cloudformation/home?region=us-east-1#/stacks/create/review?stackName=hermes-bedrock&templateURL=https://sharefile-jiade.s3.cn-northwest-1.amazonaws.com.cn/hermes-bedrock.yaml) |
| **US West (Oregon)** | [![Launch Stack](https://s3.amazonaws.com/cloudformation-examples/cloudformation-launch-stack.png)](https://console.aws.amazon.com/cloudformation/home?region=us-west-2#/stacks/create/review?stackName=hermes-bedrock&templateURL=https://sharefile-jiade.s3.cn-northwest-1.amazonaws.com.cn/hermes-bedrock.yaml) |
| **EU (Ireland)** | [![Launch Stack](https://s3.amazonaws.com/cloudformation-examples/cloudformation-launch-stack.png)](https://console.aws.amazon.com/cloudformation/home?region=eu-west-1#/stacks/create/review?stackName=hermes-bedrock&templateURL=https://sharefile-jiade.s3.cn-northwest-1.amazonaws.com.cn/hermes-bedrock.yaml) |
| **Asia Pacific (Tokyo)** | [![Launch Stack](https://s3.amazonaws.com/cloudformation-examples/cloudformation-launch-stack.png)](https://console.aws.amazon.com/cloudformation/home?region=ap-northeast-1#/stacks/create/review?stackName=hermes-bedrock&templateURL=https://sharefile-jiade.s3.cn-northwest-1.amazonaws.com.cn/hermes-bedrock.yaml) |

> The default model uses a **global** cross-region inference profile, so it works in all five regions above. Global profiles can serve a request from any commercial AWS Region; if your data must stay in one geography, switch to a geographic profile (for example `eu.anthropic.claude-sonnet-5-5` in eu-west-1 or `jp.anthropic.claude-sonnet-5-5` in ap-northeast-1) with `hermes model` after deployment. Setup stops early with a clear error if the chosen model is not offered in the stack's region.

**What happens automatically:**
- Creates VPC, subnets, security groups
- Launches EC2 instance (Ubuntu 24.04)
- Installs Hermes Agent `v1.0.2` (pinned, `HermesVersion` parameter) with the official installer, which manages its own Python 3.14 through `uv`, plus the `bedrock` and `anthropic` extras
- Configures Bedrock as the default provider with IAM role authentication
- Signals CloudFormation when ready

### CLI Deploy (Alternative)

```bash
git clone https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock.git
cd sample-hermes-agent-on-aws-with-bedrock
./deploy.sh hermes-bedrock us-east-1 your-keypair
```

---

## Connect to Your Instance

After deployment, go to the **CloudFormation Outputs** tab.

### Option A: EC2 Console (Easiest — no setup required)

1. Go to [EC2 Console → Instances](https://console.aws.amazon.com/ec2/home#Instances:)
2. Find the instance named `hermes-bedrock-instance`
3. Select it → click **Connect** (top right)
4. Choose **Session Manager** tab → click **Connect**
5. In the terminal:

```bash
sudo su - ubuntu
hermes chat
```

### Option B: SSM from Your Terminal

```bash
# Copy from CloudFormation Outputs → Step2ConnectSSM
aws ssm start-session --target i-0xxxxxxxxxxxx --region us-east-1

# Then:
sudo su - ubuntu
hermes chat
```

> Requires [SSM Session Manager Plugin](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-install-plugin.html) installed locally.

### Option C: SSH

Only if you set `AllowedSSHCIDR` to your IP during deployment:

```bash
ssh -i your-key.pem ubuntu@<public-ip>
hermes chat
```

---

## Using Hermes Agent

### Optional AWS Skills

Three Hermes skills ship in [`skills/aws/`](skills/aws/) and can be pre-installed at deploy time. Each is off by default; turning one on also adds only the read-only permissions it needs to the instance role.

| Parameter | Skill | What it does | Extra permissions |
|---|---|---|---|
| `EnableBillingSkill` | `aws-billing-summary` | Month-to-date cost by service vs. the same days last month (Cost Explorer) | `ce:GetCostAndUsage` |
| `EnableCloudWatchSkill` | `cloudwatch-error-summary` | Most frequent error lines in chosen log groups (Logs Insights) | `logs:DescribeLogGroups`, `logs:StartQuery`, `logs:GetQueryResults`, `logs:StopQuery` |
| `EnableModelSwitchSkill` | `bedrock-model-switch` | Lists models offered in the region, checks an ID and switches `model.default` | none |

Then ask Hermes, for example: "How is my AWS bill this month compared with last month?" Cost Explorer requests and Logs Insights scans are billed by AWS; each skill's `SKILL.md` lists the details.

### Messaging Channels

Provide credentials at deploy time and the template starts the Hermes messaging gateway as a systemd user service. Every channel below connects **outbound** (WebSocket or long polling), so no inbound port or public URL is needed. Tokens and secrets go to AWS Secrets Manager; the instance role can read only the stack's own secrets.

| Channel | Parameters | Hermes support |
|---|---|---|
| Feishu / Lark | `FeishuAppId`, `FeishuAppSecret` | official `feishu` plugin |
| Telegram | `TelegramBotToken`, `TelegramAllowedUsers` | core (long polling) |
| Slack | `SlackBotToken` (`xoxb-`), `SlackAppToken` (`xapp-`), `SlackAllowedUsers` | core (Socket Mode) |
| Discord | `DiscordBotToken`, `DiscordAllowedUsers` | core (Gateway WebSocket; turn on Message Content Intent) |
| QQ Bot | `QQBotAppId`, `QQBotClientSecret`, `QQBotAllowedUsers` | official `qqbot` plugin |

> **Stacks created before the 2026-12-19 gateway fix:** the installer records `gateway.service_install_choice: decline`, and the old setup step (`hermes gateway install --if-missing`) honoured it, so the gateway service was never installed and channels did not start. Check with `hermes gateway status` on the instance. Fix it in place, without a stack update (tested: the service is installed, enabled, starts again after a reboot):
>
> ```bash
> aws ssm send-command --region <region> --instance-ids <instance-id> --document-name AWS-RunShellScript \
>   --parameters 'commands=["loginctl enable-linger ubuntu","sudo -H -u ubuntu env XDG_RUNTIME_DIR=/run/user/$(id -u ubuntu) /home/ubuntu/.local/bin/hermes gateway install --start-on-login < /dev/null"]'
> ```
>
> Updating such a stack to the current template changes the instance's UserData, so CloudFormation stops and starts the instance once (about 1 minute in our test; same instance and EBS data, new public IP). UserData does not run again after the first boot, so the update alone does not install the service; run the command above. Set `UbuntuAmiId` to the instance's current AMI when you update (see [docs/mobile-app-cloudfront.md](docs/mobile-app-cloudfront.md#option-2-existing-stack-keeps-the-instance-and-its-data)).

Leave the `*AllowedUsers` parameter empty to use DM pairing: an unknown user gets a one-time code, and you approve it on the instance with `hermes pairing approve <platform> <code>`. Setup guides for each platform: [Hermes messaging docs](https://hermes-agent.nousresearch.com/docs/user-guide/messaging/). Other platforms (WhatsApp, Matrix, Teams, Weixin, DingTalk, WeCom, ...) can be added after deployment with `hermes gateway setup`; see [ROADMAP.md](ROADMAP.md).

### Hermes Mobile App (Optional)

Set `EnableMobileAccess=true` to use the [Hermes Mobile](https://hermes-agent.nousresearch.com/docs/user-guide/mobile) app with this instance. The phone connects over HTTPS to an Amazon CloudFront distribution, which reaches the gateway on the instance's private IP through a VPC origin; no inbound port is open to the internet and nothing besides the app is installed on the phone. Sign-in uses a session token kept in Secrets Manager (`MobileAppTokenCommand` output). Messaging channels keep working. It adds a NAT gateway, about $37/month in us-east-1.

Existing stacks can turn it on in place without replacing the instance, but pin the current AMI first. Steps, security model, cost, measured latency and cleanup: [docs/mobile-app-cloudfront.md](docs/mobile-app-cloudfront.md).

### Feishu (飞书) Integration — Zero Extra Steps

If you provided `FeishuAppId` and `FeishuAppSecret` during deployment, the Feishu gateway is already running. Just message your bot in Feishu — it works immediately.

Since Hermes v1.0, Feishu/Lark ships as the official `feishu` plugin. The template stores the App Secret in AWS Secrets Manager (not in instance user data), installs the plugin with `hermes plugins install feishu`, writes `FEISHU_APP_ID` / `FEISHU_APP_SECRET` to `~/.hermes/.env`, and starts the gateway with `hermes gateway install`.

**Don't have a Feishu app yet?** Create one in 2 minutes:
1. Go to [open.feishu.cn](https://open.feishu.cn) → Create App → Custom App
2. Enable "Bot" capability, add "Receive messages" event permission
3. Copy the App ID and App Secret
4. Redeploy the stack with these values, or connect and run `hermes plugins install feishu`, add them to `~/.hermes/.env`, then `hermes gateway install`

### Commands

| Command | What it does |
|---------|-------------|
| `hermes chat` | Start interactive conversation |
| `hermes chat -q "question"` | Single question, get answer, exit |
| `hermes model` | Switch Bedrock models |
| `hermes doctor` | Check Bedrock access and configuration |
| `hermes gateway setup` | Connect Telegram / Discord / Slack / Feishu |
| `hermes gateway start` | Start the messaging gateway |

### In-Session Commands

| Command | What it does |
|---------|-------------|
| `/model global.amazon.nova-2-lite-v1:0` | Switch model mid-conversation |
| `/usage` | Show token count and cost |
| `/new` | Start fresh conversation |
| `Ctrl+C` | Interrupt current generation |
| `/exit` | Exit |

---

## Available Bedrock Models

Availability in the five Launch Stack regions, read with `aws bedrock list-inference-profiles` / `list-foundation-models` on 2026-12-13:

| Model | ID | us-east-1 | us-east-2 | us-west-2 | eu-west-1 | ap-northeast-1 | Best For |
|-------|-----|:-:|:-:|:-:|:-:|:-:|---------|
| **Claude Sonnet 5.5** (default) | `global.anthropic.claude-sonnet-5-5` | ✅ | ✅ | ✅ | ✅ | ✅ | General purpose, coding |
| **Claude Opus 5.5** | `global.anthropic.claude-opus-5-5` | ✅ | ✅ | ✅ | ✅ | ✅ | Most capable, complex reasoning |
| **Claude Haiku 5.5** | `global.anthropic.claude-haiku-5-5` | ✅ | ✅ | ✅ | ✅ | ✅ | Fast, cheap |
| **Claude Sonnet 4.6** | `global.anthropic.claude-sonnet-4-6` | ✅ | ✅ | ✅ | ✅ | ✅ | Previous generation |
| **Amazon Nova 2 Lite** | `global.amazon.nova-2-lite-v1:0` | ✅ | ✅ | ✅ | ✅ | ✅ | AWS-native, fast, 1M context |
| **Kimi K3.1** | `global.moonshotai.kimi-k3.1` | ✅ | ✅ | ✅ | ✅ | ✅ | Open-weight, long context (check your Bedrock quota) |
| **Amazon Nova Pro** | `us.amazon.nova-pro-v1:0` | ✅ | ✅ | ✅ | — | — | AWS-native, balanced (use `eu.` / `apac.` after deploy elsewhere) |
| **GLM 5** | `zai.glm-5` | ✅ | ✅ | ✅ | — | ✅ | Open-weight |
| **DeepSeek V3.2** | `deepseek.v3.2` | ✅ | ✅ | ✅ | — | ✅ | Strong open model |

> Use `hermes model` to discover all available models in your region dynamically.

---

## Architecture

```
You → Telegram/Discord/Slack/Feishu → EC2 (Hermes Agent) → Bedrock (Claude/Nova/...)
                                            ↓
                                      Your AWS Account
                                      (Private, Audited, Compliant)
```

| Component | Purpose |
|-----------|---------|
| EC2 (t3.medium default; t4g/c7g Graviton optional) | Runs Hermes Agent + gateway |
| IAM Role | Authenticates with Bedrock — no API keys |
| SSM Session Manager | Secure access — no open ports |
| VPC Endpoints (optional) | Private network to Bedrock |
| CloudFront VPC origin + NAT gateway (optional, `EnableMobileAccess`) | HTTPS entry for the Hermes Mobile app; the instance subnet becomes private |

## Cost

Monthly estimate in **us-east-1, On-Demand, 730 hours**, prices read from the AWS Price List API on 2026-12-13. Excludes Bedrock tokens, data transfer, and T-instance CPU credits beyond the baseline (unlimited mode). Other regions cost more or less; check the [AWS Pricing Calculator](https://calculator.aws/).

| Instance type | Arch | vCPU / RAM | $/hour | EC2 / month | Total with VPC endpoints | Total without |
|---|---|---|---:|---:|---:|---:|
| t3.small | x86_64 | 2 / 2 GiB | 0.0208 | $15.18 | $50.43 | $21.23 |
| **t3.medium** (default) | x86_64 | 2 / 4 GiB | 0.0416 | $30.37 | $65.62 | $36.42 |
| t3.large | x86_64 | 2 / 8 GiB | 0.0832 | $60.74 | $95.99 | $66.79 |
| t3.xlarge | x86_64 | 4 / 16 GiB | 0.1664 | $121.47 | $156.72 | $127.52 |
| t4g.small | arm64 (Graviton2) | 2 / 2 GiB | 0.0168 | $12.26 | $47.51 | $18.31 |
| t4g.medium | arm64 (Graviton2) | 2 / 4 GiB | 0.0336 | $24.53 | $59.78 | $30.58 |
| t4g.large | arm64 (Graviton2) | 2 / 8 GiB | 0.0672 | $49.06 | $84.31 | $55.11 |
| t4g.xlarge | arm64 (Graviton2) | 4 / 16 GiB | 0.1344 | $98.11 | $133.36 | $104.16 |
| c7g.large | arm64 (Graviton3) | 2 / 4 GiB | 0.0725 | $52.93 | $88.18 | $58.98 |
| c7g.xlarge | arm64 (Graviton3) | 4 / 8 GiB | 0.1450 | $105.85 | $141.10 | $111.90 |

Fixed items included in both totals: EBS 30 GB gp3 at $0.08/GB-month = $2.40, and one public IPv4 address at $0.005/hour = $3.65. "With VPC endpoints" adds 4 interface endpoints (Bedrock runtime, SSM, SSM Messages, EC2 Messages) in one AZ at $0.01/hour each = $29.20, plus $0.01 per GB processed. The optional Feishu secret adds $0.40/month (Secrets Manager).

`EnableMobileAccess=true` adds a NAT gateway with its IPv4 address ($36.50/month plus $0.045/GB) and a Secrets Manager secret ($0.40/month); see [docs/mobile-app-cloudfront.md](docs/mobile-app-cloudfront.md#cost).

`CreateVPCEndpoints=false` saves about $29/month; Bedrock and SSM traffic then goes over the internet through the instance's public IP, still encrypted with TLS and authenticated with the instance role.

Graviton (t4g, c7g) instances use the arm64 Ubuntu 24.04 AMI, picked automatically. The Hermes installer ships linux-arm64 builds of its tools (Python, uv, Node.js, ripgrep, Chromium); the arm64 path has not yet been tested end to end in a stack.

## Cleanup

```bash
aws cloudformation delete-stack --stack-name hermes-bedrock --region us-east-1
```

Or delete from the [CloudFormation Console](https://console.aws.amazon.com/cloudformation/).

---

## About the Bedrock Integration

This deployment uses our **native Bedrock Converse API integration** — not the OpenAI-compatible endpoint.

### What We Built

| Component | Description |
|-----------|-------------|
| `agent/bedrock_adapter.py` | Converse API adapter — message/tool conversion, streaming with delta callbacks, interrupt support |
| AWS credential chain | IAM roles, SSO, env vars, IMDS — zero API key management |
| Dynamic model discovery | `ListFoundationModels` + `ListInferenceProfiles` with caching |
| Guardrails | Optional Bedrock Guardrails via `config.yaml` |
| Error classification | `ThrottlingException`, `ModelNotReadyException`, context overflow — proper retry/backoff |
| Context lengths | Static table for all Bedrock models, correct compression thresholds |
| Usage pricing | Accurate `/usage` cost tracking for Bedrock models |
| `hermes doctor` | Bedrock diagnostics — credential detection, API health, model count |
| `hermes auth` | AWS IAM identity and region display |
| `/model` switch | Mid-conversation model switching with Bedrock discovery validation |

### Implementation Reference

Follows the same architecture as [OpenClaw's `extensions/amazon-bedrock/`](https://github.com/openclaw/openclaw/tree/main/extensions/amazon-bedrock) plugin. IMDS credential detection addresses the same issue as [OpenClaw PR #62673](https://github.com/openclaw/openclaw/pull/62673).

### Testing

- **137 automated tests** — all passing on Python 3.11 + 3.14
- **5 models end-to-end** (April 2026, before the upstream merge) — Claude Opus 4.8, Claude Sonnet 4.6, Nova Pro, DeepSeek V3.2, Llama 4 Scout
- **CloudFormation end-to-end** — stack deploy → SSM connect → `hermes chat` → multi-model
- **Gateway verified** — Feishu messaging platform tested with auto-reconnect

### Related Links

| Resource | URL |
|----------|-----|
| Hermes Agent Bedrock PR | [#7920](https://github.com/NousResearch/hermes-agent/pull/7920) |
| Feature Request Issue | [#3863](https://github.com/NousResearch/hermes-agent/issues/3863) |
| OpenClaw on AWS (reference) | [clawdbot-aws-bedrock](https://github.com/JiaDe-Wu/clawdbot-aws-bedrock) |
| OpenClaw on AWS (aws-samples) | [sample-Moltbot-on-AWS-with-Bedrock](https://github.com/aws-samples/sample-Moltbot-on-AWS-with-Bedrock) |

---

## Security

- 🔐 **No API keys** — IAM role authentication via instance metadata
- 🔒 **No open ports** — SSM Session Manager (SSH optional, disabled by default). With `EnableMobileAccess=true`, port 9120 accepts only CloudFront's origin-facing servers and requires the session token
- 🛡️ **Private network** — VPC Endpoints keep Bedrock traffic off the internet (optional)
- 📊 **Audit trail** — CloudTrail logs every Bedrock API call

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to propose changes and run the checks, [ROADMAP.md](ROADMAP.md) for planned work and good first issues, and [CHANGELOG.md](CHANGELOG.md) for what changed. A design for an Amazon Bedrock AgentCore Runtime option is in [docs/agentcore-runtime-design.md](docs/agentcore-runtime-design.md).

## License

MIT. Hermes Agent is [MIT licensed](https://github.com/NousResearch/hermes-agent/blob/main/LICENSE).

---

**Built for AWS customers who want a self-improving AI agent on infrastructure they control.**
