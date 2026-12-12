# Optional AWS skills

Hermes Agent skills that the CloudFormation template can pre-install into `~/.hermes/skills/aws/`. Each one is off by default and has its own parameter:

| Skill | Parameter | Extra instance-role permissions (read-only) |
|---|---|---|
| `aws-billing-summary` | `EnableBillingSkill` | `ce:GetCostAndUsage` |
| `cloudwatch-error-summary` | `EnableCloudWatchSkill` | `logs:DescribeLogGroups`, `logs:StartQuery`, `logs:GetQueryResults`, `logs:StopQuery` |
| `bedrock-model-switch` | `EnableModelSwitchSkill` | none (uses the Bedrock list permissions the role already has) |

The skills call the AWS CLI from small standard-library Python scripts in each `scripts/` directory, so they also work on any machine with the AWS CLI and credentials: copy a skill directory into `~/.hermes/skills/aws/`.

The template installs these files from a fixed commit of this repository (`SKILLS_COMMIT` in the UserData of `hermes-bedrock.yaml`). After changing a skill, update that commit in the same or a follow-up pull request.
