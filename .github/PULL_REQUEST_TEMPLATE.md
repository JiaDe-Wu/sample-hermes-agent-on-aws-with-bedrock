## What changed

<!-- One topic per PR. List the parameters, resources, permissions or docs you changed. -->

## How it was verified

- [ ] `cfn-lint hermes-bedrock.yaml`
- [ ] `aws cloudformation validate-template --template-body file://hermes-bedrock.yaml`
- [ ] `actionlint` (if workflows changed)
- [ ] `bash -n` / `shellcheck` on rendered UserData (if UserData changed)
- [ ] Real stack: region ______, model ______, `hermes --version` and one `hermes chat -q` (if install steps changed)

<!-- Paste the relevant output. Remove account IDs and secrets. -->

## Not verified / needs a stack test

## Checklist

- [ ] No new inbound security group rules
- [ ] New IAM permissions are the minimum needed and gated by a parameter when optional
- [ ] No secrets in UserData or outputs
- [ ] `CHANGELOG.md` updated under `Unreleased`
