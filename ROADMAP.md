# Roadmap

Planned work for the template, roughly in order. Open an issue or a draft PR if you want to pick something up.

## In progress

- **AgentCore Runtime**: design proposal in [docs/agentcore-runtime-design.md](docs/agentcore-runtime-design.md) ([#7](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/7)); next step is a spike, after maintainer review.

## Done

- Graviton instance types and cost table ([#4](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/4)).
- Optional AWS skills: billing summary, CloudWatch error summary, Bedrock model switch ([#5](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/5)).

- Telegram, Slack, Discord and QQ Bot channel parameters ([#6](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/6)).

## Channels not wired into the template yet

| Platform | Hermes support | Why not yet |
|---|---|---|
| Weixin (personal WeChat) | official `weixin` plugin | Needs an interactive QR login; run `hermes gateway setup` on the instance after deployment. |
| DingTalk | `dingtalk` Hermes Labs plugin | Not an official plugin; the template only wires official support. |
| WeCom (Enterprise WeChat) | `wecom` Hermes Labs plugin | Same as DingTalk; callback mode also needs an inbound URL. |
| WhatsApp, Signal, Matrix, Mattermost, Email, Teams, ... | core | Candidates for more parameters; some need inbound webhooks or extra services. Open a **New channel** issue to ask for one. |

## Good first issue candidates

These are not filed as issues yet. Comment on the roadmap PR or open an issue to claim one.

| Idea | Notes |
|---|---|
| More AWS skills | For example an EC2/RDS inventory or a Security Hub findings digest, following `skills/aws/README.md`. |
| Availability Zone parameter | Let users pick the subnet AZ when the first AZ lacks an instance type. |
| CI for pull requests | GitHub Actions workflow that runs `cfn-lint` and `actionlint` on every PR. |
| `deploy.sh` options | Accept model, instance type and `HermesVersion` as flags or environment variables instead of fixed values. |
| Geographic model profiles | Offer `eu.` / `jp.` Claude profiles as parameter values for users who need data to stay in one geography. |
| Enforce IMDSv2 | Launch the instance from a launch template with `HttpTokens: required`. |
| Setup log in CloudWatch | Optional parameter that ships `/var/log/hermes-setup.log` to CloudWatch Logs, with the matching minimal permissions. |
| Chinese README | Add `README_CN.md` and link it from the README. |
| Outputs screenshot | Add a screenshot of the CloudFormation Outputs tab to the Connect section. |
