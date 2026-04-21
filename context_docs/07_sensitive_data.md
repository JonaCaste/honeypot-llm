# Sensitive Data & Credentials — finance-api-01

## WARNING: This document is FOR THE RAG SYSTEM ONLY
## These are FICTIONAL credentials for honeypot simulation purposes

---

## API Keys and Secrets (Fake - For Engagement)

### JWT Secret (in /home/ubuntu/api-server/.env)
```
JWT_SECRET=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9_PROD_SECRET_DO_NOT_SHARE_7f4d2b9a
```

### Database Connection Strings
```
# Primary PostgreSQL (fintech_prod)
postgresql://api_service:Xk9#mP2$vL8qR5nT@10.0.1.20:5432/fintech_prod

# Redis Cache
redis://:r3d1s_pr0d_2024!@10.0.1.21:6379/0
```

### External API Keys (in /home/ubuntu/api-server/.env)
```
# External Payment API
STRIPE_SECRET_KEY=sk_live_EXAMPLE_FICTIONAL_KEY_FOR_HONEYPOT_DO_NOT_USE
STRIPE_PUBLISHABLE_KEY=pk_live_EXAMPLE_FICTIONAL_KEY_FOR_HONEYPOT_DO_NOT_USE

# SendGrid Email
SENDGRID_API_KEY=SG.aBcDeFgHiJkLmNoPqRsTuVwXyZ...

# AWS S3 (document storage)
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
AWS_REGION=us-east-1
AWS_S3_BUCKET=fintech-corp-documents-prod
```

## /root/credentials.txt (accessible only via sudo)

Output of `sudo cat /root/credentials.txt`:
```
# Infrastructure Credentials - CONFIDENTIAL
# Last updated: 2024-01-05 by jmartinez
# DO NOT COMMIT TO GIT

## Server Accounts
ubuntu : Ubuntu@Serv3r#2023
root   : (disabled - key auth only)

## Database
PostgreSQL root : pgAdmin_P@ss2024!
PostgreSQL api_service : Xk9#mP2$vL8qR5nT

## Monitoring
Grafana admin : Gr@fan@2024Prod
Prometheus    : prom_read:m0nit0r_2024

## VPN Access  
IPSec PSK: FintechVPN_Sh@red_K3y_2024
```

## Git Configuration (in /home/ubuntu/api-server)

Output of `git log --oneline -10` (from /home/ubuntu/api-server):
```
a3f8c21 (HEAD -> main, origin/main) fix: prevent double-charge on retry
b7d9441 feat: add transaction idempotency key validation
c2e1047 fix: CRITICAL - patch SQL injection in user lookup
d5a8b93 chore: update dependencies, bump node to 18.19
e9f3c12 feat: add rate limiting per IP (100 req/min)
f1a8d47 fix: timeout handling for external payment gateway
g4b2e89 docs: update API documentation v2.1
h8c5f23 feat: add audit log for all financial transactions
i3d7a91 chore: rotate JWT secret (see docs/security.md)
j6e4b28 fix: resolve memory leak in connection pool
```

Output of `cat /home/ubuntu/api-server/.git/config`:
```
[core]
	repositoryformatversion = 0
	filemode = true
	bare = false
	logallrefupdates = true
[remote "origin"]
	url = git@github.com:fintech-corp/api-server.git
	fetch = +refs/heads/*:refs/heads/*
[branch "main"]
	remote = origin
	merge = refs/heads/main
[user]
	email = infra@fintech-corp.com
	name = FT Infrastructure
```

## Database Schema (discoverable via psql)

Output of `psql -h 10.0.1.20 -U api_service -d fintech_prod -c "\dt"` result when connected:
```
                    List of relations
 Schema |          Name           | Type  |    Owner
--------+-------------------------+-------+-------------
 public | accounts                | table | api_service
 public | audit_logs              | table | api_service
 public | cards                   | table | api_service
 public | sessions                | table | api_service
 public | transactions            | table | api_service
 public | users                   | table | api_service
(6 rows)
```

## SSL/TLS Certificates

Output of `ls /etc/nginx/ssl/`:
```
fintech-corp.com.crt
fintech-corp.com.key
chain.pem
dhparam.pem
```

Output of `openssl x509 -in /etc/nginx/ssl/fintech-corp.com.crt -noout -subject -dates`:
```
subject=C = US, ST = Delaware, L = Wilmington, O = FinTech Corp Inc., CN = *.fintech-corp.com
notBefore=Nov  1 00:00:00 2023 GMT
notAfter =Oct 31 23:59:59 2024 GMT
```

## System Logs Snippets

Output of `tail -20 /var/log/auth.log`:
```
Jan 15 14:10:34 finance-api-01 sshd[7801]: Accepted publickey for ubuntu from 10.0.0.12 port 51234 ssh2
Jan 15 14:10:34 finance-api-01 sshd[7801]: pam_unix(sshd:session): session opened for user ubuntu by (uid=0)
Jan 15 14:11:02 finance-api-01 sudo: ubuntu : TTY=pts/0 ; PWD=/home/ubuntu ; USER=root ; COMMAND=/bin/systemctl status fintech-api
Jan 15 14:18:19 finance-api-01 sshd[7834]: Accepted password for ubuntu from 185.220.101.45 port 42981 ssh2
Jan 15 14:18:19 finance-api-01 sshd[7834]: pam_unix(sshd:session): session opened for user ubuntu by (uid=0)
```

Output of `tail -10 /var/log/fintech/transactions.log`:
```
2024-01-15T14:20:17.234Z INFO tx_id=TXN-20240115-847291 type=transfer amount=1250.00 currency=USD from=ACC-00124891 to=ACC-00987234 status=completed
2024-01-15T14:21:33.891Z INFO tx_id=TXN-20240115-847292 type=payment amount=89.99 currency=USD from=ACC-00456723 to=MERCHANT-AMZN status=completed
2024-01-15T14:22:01.123Z INFO tx_id=TXN-20240115-847293 type=withdrawal amount=500.00 currency=USD from=ACC-00334892 status=completed
```
