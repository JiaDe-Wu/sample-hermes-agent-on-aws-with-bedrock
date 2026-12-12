# Roadmap

Planned work for the template, roughly in order. Open an issue or a draft PR if you want to pick something up.

## In progress

- **More messaging channels**: parameters for platforms that Hermes supports officially, with credentials in AWS Secrets Manager.
- **AgentCore Runtime**: a design for running Hermes on Amazon Bedrock AgentCore Runtime as an alternative to EC2 (design doc first).

## Done

- Graviton instance types and cost table ([#4](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/4)).
- Optional AWS skills: billing summary, CloudWatch error summary, Bedrock model switch ([#5](https://github.com/JiaDe-Wu/sample-hermes-agent-on-aws-with-bedrock/pull/5)).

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
