# Changelog

Notable changes to this template. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). There are no tagged releases yet; changes are listed by pull request.

## Unreleased

### Fixed
- Messaging channels: the setup step installs the gateway service with `hermes gateway install --start-on-login`. The previous `--if-missing` honoured the installer's recorded `decline`, so the service was never installed and channels did not start. Existing stacks: run the SSM command in the README's Messaging Channels section.

### Added
- Optional Hermes Mobile app access with `EnableMobileAccess`: CloudFront VPC origin and distribution, NAT gateway for a private instance subnet, port 9120 open to CloudFront only, session token in Secrets Manager, gateway configured by an SSM association so existing stacks keep their instance; guide in `docs/mobile-app-cloudfront.md`.
- `UbuntuAmiId` parameter to pin the instance AMI, so a stack update does not replace the instance when Canonical publishes a newer AMI.
- Design proposal for running Hermes on Amazon Bedrock AgentCore Runtime, `docs/agentcore-runtime-design.md` ([#7](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/7)).
- Optional Telegram, Slack, Discord and QQ Bot channels (credentials in one Secrets Manager secret, outbound connections only, DM pairing when no allowlist is given) ([#6](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/6)).
- Optional AWS skills (`aws-billing-summary`, `cloudwatch-error-summary`, `bedrock-model-switch`) with `EnableBillingSkill`, `EnableCloudWatchSkill` and `EnableModelSwitchSkill` parameters, off by default; each adds only read-only permissions ([#5](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/5)).
- AWS Graviton instance types (t4g.small to t4g.xlarge, c7g.large, c7g.xlarge) with automatic arm64 AMI and AWS CLI selection, and a monthly cost table in the README ([#4](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/4)).
- Community files: contributing guide, issue forms (bug, feature, new channel), pull request template, roadmap and this changelog ([#3](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/3)).
- UserData checks that the chosen Bedrock model is offered in the stack's region and stops early if not ([#2](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/2)).
- `HermesVersion` parameter (default `v1.0.2`) ([#1](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/1)).

### Changed
- Default model `global.anthropic.claude-sonnet-5-5`; Claude, Nova 2 Lite and Kimi K3.1 use `global.*` profiles that work in all five Launch Stack regions; `us.zai.glm-5.4` replaced with `zai.glm-5` ([#2](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/2)).
- Hermes Agent is installed with the official v1.0 installer pinned to a release tag, with the `bedrock` and `anthropic` extras; Python 3.14 is managed by the installer ([#1](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/1)).
- Feishu/Lark uses the official `feishu` plugin; the App Secret is stored in AWS Secrets Manager instead of instance user data ([#1](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/1)).
- Approval setting written as `approvals.mode: smart`, the key Hermes v1.0 reads ([#1](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/1)).
- Model list refreshed to Claude 5.5, Nova 2 Lite, Kimi K3.1 and others; LEGACY Llama 4 removed ([#1](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/1)).
- Traffic workflow reads the `TRAFFIC_TOKEN` secret, skips without it, and records only HTTP 200 responses ([#1](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/1)).

### Removed
- Fork-branch install option, unused SSM parameter and CloudWatch agent permissions, and HTTP 403 traffic records ([#1](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/1)).
- Dead `README_CN.md` link ([#2](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/2)).

### Fixed
- Setup failed when Ubuntu's first-boot apt jobs held the dpkg lock (`Could not get lock /var/lib/dpkg/lock-frontend`); apt now waits up to 10 minutes for the lock ([#8](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/8)).
- Setup failures now signal FAILURE to CloudFormation instead of success ([#1](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/1)).
