# Roadmap

Planned work for the template, roughly in order. Open an issue or a draft PR if you want to pick something up.

## In progress

- **Graviton and cost**: arm64 instance types (t4g, c7g) with the matching Ubuntu AMI, and a monthly cost table in the README.
- **Optional AWS skills**: pre-installed Hermes skills for a monthly billing summary (Cost Explorer), a CloudWatch error-log summary and switching the Bedrock model, each off by default and adding only read-only permissions when enabled.
- **More messaging channels**: parameters for platforms that Hermes supports officially, with credentials in AWS Secrets Manager.
- **AgentCore Runtime**: a design for running Hermes on Amazon Bedrock AgentCore Runtime as an alternative to EC2 (design doc first).

## Good first issue candidates

These are not filed as issues yet. Comment on the roadmap PR or open an issue to claim one.

| Idea | Notes |
|---|---|
| CI for pull requests | GitHub Actions workflow that runs `cfn-lint` and `actionlint` on every PR. |
| `deploy.sh` options | Accept model, instance type and `HermesVersion` as flags or environment variables instead of fixed values. |
| Geographic model profiles | Offer `eu.` / `jp.` Claude profiles as parameter values for users who need data to stay in one geography. |
| Enforce IMDSv2 | Launch the instance from a launch template with `HttpTokens: required`. |
| Setup log in CloudWatch | Optional parameter that ships `/var/log/hermes-setup.log` to CloudWatch Logs, with the matching minimal permissions. |
| Chinese README | Add `README_CN.md` and link it from the README. |
| Outputs screenshot | Add a screenshot of the CloudFormation Outputs tab to the Connect section. |
