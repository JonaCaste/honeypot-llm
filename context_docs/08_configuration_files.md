# Configuration Files — finance-api-01

## Nginx Configuration

Output of `cat /etc/nginx/nginx.conf`:
```
user www-data;
worker_processes auto;
pid /run/nginx.pid;
include /etc/nginx/modules-enabled/*.conf;

events {
	worker_connections 768;
	multi_accept on;
}

http {
	sendfile on;
	tcp_nopush on;
	types_hash_max_size 2048;
	server_tokens off;

	include /etc/nginx/mime.types;
	default_type application/octet-stream;

	ssl_protocols TLSv1.2 TLSv1.3;
	ssl_prefer_server_ciphers on;

	access_log /var/log/nginx/access.log;
	error_log /var/log/nginx/error.log;

	gzip on;

	include /etc/nginx/conf.d/*.conf;
	include /etc/nginx/sites-enabled/*;
}
```

Output of `cat /etc/nginx/sites-enabled/fintech-api`:
```
upstream fintech_backend {
    server 10.0.1.15:3000;
    keepalive 32;
}

server {
    listen 80;
    server_name api.fintech-corp.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.fintech-corp.com;

    ssl_certificate     /etc/nginx/ssl/fintech-corp.com.crt;
    ssl_certificate_key /etc/nginx/ssl/fintech-corp.com.key;
    ssl_session_timeout 1d;
    ssl_session_cache   shared:SSL:10m;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;

    location /api {
        proxy_pass http://fintech_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 60s;
        proxy_read_timeout 120s;
    }

    location /health {
        proxy_pass http://fintech_backend/api/v2/health;
        access_log off;
    }
}
```

## PostgreSQL Configuration

Output of `cat /etc/postgresql/15/main/postgresql.conf` (key settings):
```
# CONNECTION
listen_addresses = '10.0.1.15,127.0.0.1'
port = 5432
max_connections = 200
superuser_reserved_connections = 3

# AUTHENTICATION
ssl = on
ssl_cert_file = 'server.crt'
ssl_key_file = 'server.key'
password_encryption = scram-sha-256

# MEMORY
shared_buffers = 4GB
effective_cache_size = 12GB
maintenance_work_mem = 1GB
work_mem = 20MB

# LOGGING
log_destination = 'csvlog'
logging_collector = on
log_directory = '/var/log/postgresql'
log_filename = 'postgresql-%Y-%m-%d_%H%M%S.log'
log_min_duration_statement = 1000
log_line_prefix = '%m [%p] %q%u@%d '

# AUTOVACUUM
autovacuum = on
autovacuum_max_workers = 3
```

Output of `cat /etc/postgresql/15/main/pg_hba.conf`:
```
# TYPE  DATABASE        USER            ADDRESS                 METHOD
local   all             postgres                                peer
local   all             all                                     peer
host    all             all             127.0.0.1/32            scram-sha-256
host    fintech_prod    api_service     10.0.1.0/24             scram-sha-256
host    all             all             ::1/128                 scram-sha-256
```

## Redis Configuration

Output of `cat /etc/redis/redis.conf` (key settings):
```
bind 10.0.1.15 127.0.0.1
port 6379
requirepass r3d1s_pr0d_2024!
maxmemory 4gb
maxmemory-policy allkeys-lru
appendonly yes
appendfilename "appendonly.aof"
appendfsync everysec
save 900 1
save 300 10
save 60 10000
loglevel notice
logfile /var/log/redis/redis-server.log
```

## Systemd Service File

Output of `cat /etc/systemd/system/fintech-api.service`:
```
[Unit]
Description=FinTech Corp API Server (Node.js)
After=network.target postgresql.service redis-server.service
Requires=postgresql.service

[Service]
Type=simple
User=api_admin
Group=api_admin
WorkingDirectory=/home/ubuntu/api-server
ExecStart=/opt/node/bin/node app.js
Restart=on-failure
RestartSec=5
StandardOutput=journal
StandardError=journal
Environment=NODE_ENV=production
EnvironmentFile=/home/ubuntu/api-server/.env

# Security hardening
NoNewPrivileges=true
ProtectSystem=full
ProtectHome=read-only
PrivateTmp=true

[Install]
WantedBy=multi-user.target
```

## Netplan Network Configuration

Output of `cat /etc/netplan/00-installer-config.yaml`:
```yaml
network:
  version: 2
  renderer: networkd
  ethernets:
    eth0:
      addresses:
        - 10.0.1.15/24
      routes:
        - to: default
          via: 10.0.1.1
      nameservers:
        addresses:
          - 10.0.0.53
          - 8.8.8.8
        search:
          - internal.fintech-corp.com
          - fintech-corp.com
      dhcp4: false
```

## SSH Server Configuration

Output of `cat /etc/ssh/sshd_config` (key settings):
```
Port 22
AddressFamily any
ListenAddress 0.0.0.0

HostKey /etc/ssh/ssh_host_rsa_key
HostKey /etc/ssh/ssh_host_ecdsa_key
HostKey /etc/ssh/ssh_host_ed25519_key

SyslogFacility AUTH
LogLevel INFO

LoginGraceTime 2m
PermitRootLogin prohibit-password
StrictModes yes
MaxAuthTries 6
MaxSessions 10

PubkeyAuthentication yes
AuthorizedKeysFile .ssh/authorized_keys

PasswordAuthentication yes
PermitEmptyPasswords no
ChallengeResponseAuthentication no

UsePAM yes
AllowAgentForwarding yes
X11Forwarding no
PrintMotd no
AcceptEnv LANG LC_*
Subsystem sftp /usr/lib/openssh/sftp-server
```

## /etc/environment

Output of `cat /etc/environment`:
```
PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/games:/usr/local/games:/snap/bin"
JAVA_HOME="/usr/lib/jvm/java-11-openjdk-amd64"
NODE_PATH="/opt/node/lib/node_modules"
```

## Logrotate Configuration

Output of `cat /etc/logrotate.d/fintech`:
```
/var/log/fintech/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 0640 api_admin adm
    postrotate
        systemctl kill -s HUP fintech-api.service >/dev/null 2>&1 || true
    endscript
}
```
