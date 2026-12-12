# Contributing

Thanks for helping improve Hermes Agent on AWS with Bedrock. This repository is a CloudFormation template (`hermes-bedrock.yaml`), a helper script (`deploy.sh`) and docs. Hermes Agent itself lives upstream in [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent); report agent bugs there.

## Ways to help

- Report a deployment problem with the **Bug report** issue form.
- Propose an improvement with the **Feature request** form, or ask for a messaging platform with the **New channel** form.
- Pick an item marked *good first issue* in [ROADMAP.md](ROADMAP.md).

## Making a change

1. Fork the repository and create a branch from `main`.
2. Keep each pull request to one topic. Small PRs get reviewed faster.
3. Run the checks below and paste their output in the PR description.
4. Add a line to the `Unreleased` section of [CHANGELOG.md](CHANGELOG.md).

## Checks

```bash
pip install cfn-lint
cfn-lint hermes-bedrock.yaml

# read-only API call, needs AWS credentials
aws cloudformation validate-template --template-body file://hermes-bedrock.yaml

# if you touched .github/workflows
actionlint
```

If you change UserData, render it with sample parameter values and run `bash -n` and `shellcheck` on the result.

For changes to the install steps, the best evidence is a real stack: create it in a test account, connect with SSM, run `hermes --version` and one short `hermes chat -q "..."`, then delete the stack. Say in the PR which region and model you used.

## Template rules

- Keep the default path SSM-only: no new inbound security group rules.
- Grant the instance role only the actions the template uses. Optional features add their permissions behind a parameter or condition.
- Never put secrets in UserData. Store them in AWS Secrets Manager and let the instance read only that secret.
- Pin anything the instance downloads to a version (for example `HermesVersion`).
- Model IDs must be listed as ACTIVE by `aws bedrock list-inference-profiles` or `list-foundation-models`; note the date you checked.

## License

By contributing you agree that your contributions are licensed under the [MIT License](LICENSE).
