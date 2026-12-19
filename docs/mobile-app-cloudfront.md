# Connect the Hermes Mobile app through CloudFront (no inbound port open to the internet)

`EnableMobileAccess=true` lets the [Hermes Mobile](https://hermes-agent.nousresearch.com/docs/user-guide/mobile) app reach the gateway on your instance. The phone talks HTTPS to an Amazon CloudFront distribution, and CloudFront reaches the gateway's Webapp listener (port `9120`) on the instance's private IP through a [VPC origin](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-vpc-origins.html). Nothing needs to be installed on the phone besides the app, and you do not need a domain, a VPN, or a third-party account.

Messaging channels (Feishu, Telegram, Slack, Discord, QQ Bot) keep working: they run in the same gateway process and keep their outbound connections.

## Architecture

```
Hermes Mobile ──HTTPS / WSS──> CloudFront  https://dxxxx.cloudfront.net
                                 │  HTTPS only, caching disabled, all viewer headers/cookies/query forwarded
                                 │  VPC origin (private connection, HTTP)
                                 ▼
VPC ── instance subnet (no route to the internet gateway) ── EC2: Hermes gateway, Webapp on <private IP>:9120
     │                                                         security group: 9120 from the CloudFront origin-facing prefix list only
     └─ NAT subnet ── NAT gateway ── internet gateway   (outbound only: installs, Bedrock, messaging channels)
```

What the parameter adds to the stack:

| Resource | Why |
|---|---|
| NAT subnet, NAT gateway, Elastic IP | CloudFront VPC origins need the origin in a private subnet. The instance subnet's default route moves from the internet gateway to the NAT gateway, so outbound traffic keeps working. |
| Security group rule `tcp 9120` from `com.amazonaws.global.cloudfront.origin-facing` | Only CloudFront's origin-facing servers can reach the Webapp port. |
| Secrets Manager secret (48-character session token) | The app signs in with it. The gateway reads it at each start into `$XDG_RUNTIME_DIR` (tmpfs), never to disk. |
| CloudFront VPC origin and distribution | HTTPS front door for the phone. |
| SSM State Manager association | Configures the gateway on the running instance: `webapp.enabled`, `webapp.host` = private IP, `webapp.public_url` = the distribution URL, a systemd drop-in that loads the token, then restarts the gateway and checks that `/api/status` reports `auth_required: true` with `session-token`. |

These resources do not touch the instance, so turning the parameter on for an existing stack keeps the instance and everything in `~/.hermes`. Stacks created before the 2026-12-19 gateway fix also pick up a UserData change, which stops and starts the instance once (see step 3).

## Before you start

- **Region and Availability Zone.** VPC origins are not offered in every AZ (in us-east-1 not in `use1-az3`; in ap-northeast-1 not in `apne1-az3`; see [supported Regions](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-vpc-origins.html#vpc-origins-supported-regions)). The stack uses the first AZ of the region. Check which AZ ID that is in your account:

  ```bash
  aws ec2 describe-availability-zones --region <region> --query 'AvailabilityZones[0].[ZoneName,ZoneId]' --output text
  ```

- **SSH fallback stops working.** After the switch the instance's public IP is no longer reachable. Connect with Session Manager (`Step2ConnectSSM` output), which keeps working.

## Option 1: new stack

Set **EnableMobileAccess** to `true` when you launch the stack (console or CLI). Creation took 15 minutes in our test (instead of about 8), mostly for the VPC origin and the distribution.

```bash
aws cloudformation create-stack --region us-east-1 --stack-name hermes-bedrock \
  --template-body file://hermes-bedrock.yaml --capabilities CAPABILITY_IAM \
  --parameters ParameterKey=KeyPairName,ParameterValue=<your-key> ParameterKey=EnableMobileAccess,ParameterValue=true
```

## Option 2: existing stack (keeps the instance and its data)

The template reads the latest Ubuntu AMI from SSM on every stack update. If Canonical published a newer AMI since you created the stack, an update would **replace the instance and delete `~/.hermes`**. Pin the current AMI with `UbuntuAmiId` and review a change set before you apply it.

1. Note the stack's instance and its AMI:

   ```bash
   REGION=us-east-1; STACK=hermes-bedrock
   IID=$(aws cloudformation describe-stack-resource --region $REGION --stack-name $STACK \
     --logical-resource-id HermesInstance --query StackResourceDetail.PhysicalResourceId --output text)
   AMI=$(aws ec2 describe-instances --region $REGION --instance-ids $IID \
     --query 'Reservations[0].Instances[0].ImageId' --output text)
   echo $IID $AMI
   ```

2. Create a change set with the new template. Keep every existing parameter (this also keeps NoEcho secrets such as bot tokens):

   ```bash
   PREV=$(aws cloudformation describe-stacks --region $REGION --stack-name $STACK \
     --query 'Stacks[0].Parameters[?ParameterKey!=`EnableMobileAccess` && ParameterKey!=`UbuntuAmiId`].ParameterKey' --output text \
     | tr '\t' '\n' | sed 's/.*/ParameterKey=&,UsePreviousValue=true/')
   aws cloudformation create-change-set --region $REGION --stack-name $STACK --change-set-name mobile-access \
     --template-body file://hermes-bedrock.yaml --capabilities CAPABILITY_IAM \
     --parameters $PREV ParameterKey=EnableMobileAccess,ParameterValue=true ParameterKey=UbuntuAmiId,ParameterValue=$AMI
   aws cloudformation wait change-set-create-complete --region $REGION --stack-name $STACK --change-set-name mobile-access
   aws cloudformation describe-change-set --region $REGION --stack-name $STACK --change-set-name mobile-access \
     --query 'Changes[].ResourceChange.[Action,LogicalResourceId,Replacement]' --output table
   ```

3. Check the table. `HermesInstance` shows `Modify` with Replacement `Conditional`: CloudFormation cannot compare the AMI until it runs, and with `UbuntuAmiId` set to the current AMI the value does not change. **If `HermesInstance` shows `True`, stop** and delete the change set (`aws cloudformation delete-change-set ...`). `PublicRoute` shows `Modify` / `False`; everything else is `Add`. On stacks created before the 2026-12-19 gateway fix the `HermesInstance` details also list `UserData`: CloudFormation then stops and starts the instance once during the update (about 1 minute in our test), keeping the instance ID, EBS volume and `~/.hermes`; the public IP changes.

4. Apply it and wait (15 minutes in our test):

   ```bash
   aws cloudformation execute-change-set --region $REGION --stack-name $STACK --change-set-name mobile-access
   aws cloudformation wait stack-update-complete --region $REGION --stack-name $STACK
   ```

During the update the default route switches to the NAT gateway; in our test outbound internet access dropped for about 30 seconds at that moment, while Bedrock and SSM over the VPC endpoints stayed reachable. At the end the gateway restarts once to load the Webapp settings. Messaging channels reconnect after both. If the update fails, CloudFormation rolls back to the previous state.

If no gateway service is installed (stacks with no messaging channel, or channel stacks created before the 2026-12-19 gateway fix, see the README's Messaging Channels section), the association installs it, which also starts those channels.

## Connect the app

1. Read the URL and the token (CloudFormation outputs `MobileAppUrl` and `MobileAppTokenCommand`):

   ```bash
   aws cloudformation describe-stacks --region $REGION --stack-name $STACK \
     --query 'Stacks[0].Outputs[?starts_with(OutputKey,`MobileApp`)].[OutputKey,OutputValue]' --output text
   # Run the MobileAppTokenCommand value; on macOS add | tr -d '\n' | pbcopy to copy it
   ```

2. In Hermes Mobile: **Connect to a Self-Hosted Server** → **Gateway address**, enter the `https://...cloudfront.net` URL (no port), choose **Token** under **Sign In**, paste the token, and connect.

Check from any computer first if you like:

```bash
URL=https://dxxxx.cloudfront.net; TOKEN=...
curl -s -o /dev/null -w '%{http_code}\n' $URL/api/sessions                                  # 401
curl -s -o /dev/null -w '%{http_code}\n' -H "Authorization: Bearer $TOKEN" $URL/api/sessions # 200
```

## Security model

- **The URL is public; the gateway's sign-in is the only gate.** Anyone can load `/login` and `/api/status` (version and `auth_required`). Everything else returns `401` (REST) or `403` (WebSocket) without the token. Treat the token like a password: it grants full control of the agent, including its shell.
- **No inbound port is open to the internet.** The instance subnet has no route to the internet gateway, and the security group admits `9120` only from CloudFront's origin-facing servers. Traffic from CloudFront to the instance runs over the VPC origin's private connection.
- **The token stays off disk.** It lives in Secrets Manager; the instance role can read only that secret. A systemd drop-in (`~/.config/systemd/user/hermes-gateway.service.d/mobile-access.conf`) fetches it into `/run/user/<uid>/hermes-session-token` (the `ubuntu` user's runtime dir, uid 1000 on the stock AMI) at each gateway start. If the read fails, the gateway and messaging channels still start and the Webapp stays off.
- **Rotate the token** by writing a new value and restarting the gateway:

  ```bash
  SECRET=$(aws cloudformation describe-stack-resource --region $REGION --stack-name $STACK \
    --logical-resource-id MobileSessionToken --query StackResourceDetail.PhysicalResourceId --output text)
  aws secretsmanager put-secret-value --region $REGION --secret-id "$SECRET" \
    --secret-string "$(openssl rand -base64 48 | tr -dc 'A-Za-z0-9' | head -c 48)"
  aws ssm send-command --region $REGION --instance-ids $IID --document-name AWS-RunShellScript \
    --parameters 'commands=["sudo -u ubuntu XDG_RUNTIME_DIR=/run/user/$(id -u ubuntu) systemctl --user restart hermes-gateway"]'
  ```

  Then sign in again in the app with the new token.
- **Optional: AWS WAF rate limiting.** To slow down token guessing, attach a web ACL with a rate-based rule to the distribution ([AWS WAF with CloudFront](https://docs.aws.amazon.com/waf/latest/developerguide/cloudfront-features.html)). Not part of the template; it adds AWS WAF charges.

## Cost

us-east-1 On-Demand, read from the AWS Price List API on 2026-12-19. Added on top of the [base stack](../README.md#cost):

| Item | Price | Per month (730 h) |
|---|---|---|
| NAT gateway | $0.045/hour + $0.045/GB processed | $32.85 + data |
| NAT gateway Elastic IP (public IPv4) | $0.005/hour | $3.65 |
| Secrets Manager secret | $0.40/secret-month + $0.05 per 10,000 calls | $0.40 |
| CloudFront | Per GB out and per 10,000 requests ([pricing](https://aws.amazon.com/cloudfront/pricing/)) | small for one phone's chat traffic |
| VPC origin | No charge | $0 |
| **Total** | | **about $37 + NAT data + CloudFront usage** |

With `CreateVPCEndpoints=true` (default) Bedrock and SSM traffic uses the endpoints, so NAT data is mostly package downloads and messaging traffic. The instance keeps its original public IPv4 address (and its $3.65/month) because removing it would replace the instance.

## Latency

Measured on 2026-12-19 from a laptop in Asia to a gateway in us-east-1 (CloudFront edge in Tokyo), compared with an SSM port-forwarding session to the same gateway:

| | CloudFront | SSM port forwarding |
|---|---|---|
| WebSocket `ping` round trip | 252–333 ms | 258–262 ms |
| REST `/api/sessions`, reused connection | 0.27–0.45 s | 0.29–0.50 s |
| First streamed token / full reply (short prompt) | 582–613 ms / 1.37–1.42 s | 469 ms / 1.25 s |
| WebSocket idle for 150 s | stays open | n/a |

Both are dominated by the distance to the region. Deploy in a region close to your users.

## Turn it off or clean up

- **Turn it off:** update the stack with `EnableMobileAccess=false` (keep `UbuntuAmiId` set as above; 10 minutes in our test). CloudFormation removes the distribution, VPC origin, NAT gateway, secret and the security group rule, and moves the default route back to the internet gateway; the instance is kept. The gateway's `webapp.*` settings stay in `~/.hermes/config.yaml`. With the secret gone, the next gateway start finds no token and leaves the Webapp off while the gateway and channels keep running. To remove the settings: `hermes config set webapp.enabled false`, delete `~/.config/systemd/user/hermes-gateway.service.d/mobile-access.conf`, then `systemctl --user daemon-reload && systemctl --user restart hermes-gateway`.
- **Delete the stack:** `aws cloudformation delete-stack --region $REGION --stack-name $STACK`. Disabling and deleting the distribution takes about 15 minutes.

## Troubleshooting

- **Stack update fails at `MobileGatewaySetup`:** read the association output: `aws ssm list-command-invocations --region $REGION --instance-id $IID --details --max-items 1`. The update rolls back; the instance is unchanged.
- **`MobileVpcOrigin` fails to create:** the stack's AZ is one that VPC origins do not support (see *Before you start*).
- **App shows `401` or asks again for sign-in:** the token was rotated or mistyped; read it again with `MobileAppTokenCommand`.
- **`400` for every request:** `webapp.public_url` does not match the distribution hostname. Check the `webapp:` block in `~/.hermes/config.yaml` on the instance.
