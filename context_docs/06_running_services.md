# Running Services — finance-api-01

## Systemctl Status Overview

Output of `systemctl list-units --type=service --state=running`:
```
UNIT                          LOAD   ACTIVE SUB     DESCRIPTION
cron.service                  loaded active running Regular background program processing daemon
dbus.service                  loaded active running D-Bus System Message Bus
fintech-api.service           loaded active running FinTech Corp API Server (Node.js)
multipathd.service            loaded active running Device-Mapper Multipath Device Controller
NetworkManager.service        loaded active running Network Manager
nginx.service                 loaded active running A high performance web server and a reverse proxy server
postgresql.service            loaded active running PostgreSQL RDBMS
redis-server.service          loaded active running Advanced key-value store
snapd.service                 loaded active running Snap Daemon
ssh.service                   loaded active running OpenBSD Secure Shell server
systemd-journald.service      loaded active running Journal Service
systemd-logind.service        loaded active running User Login Management
systemd-resolved.service      loaded active running Network Name Resolution
systemd-udevd.service         loaded active running Rule-based Manager for Device Events and Files
ufw.service                   loaded active running Uncomplicated firewall
unattended-upgrades.service   loaded active running Unattended Upgrades Shutdown

LOAD   = Reflects whether the unit definition was properly loaded.
ACTIVE = The high-level unit activation state.
SUB    = The low-level unit activation state.
16 loaded units listed.
```

## Individual Service Status

### fintech-api.service (Node.js API)

Output of `systemctl status fintech-api`:
```
● fintech-api.service - FinTech Corp API Server (Node.js)
     Loaded: loaded (/etc/systemd/system/fintech-api.service; enabled; vendor preset: enabled)
     Active: active (running) since Wed 2023-11-29 10:59:43 UTC; 47 days ago
   Main PID: 2451 (node)
      Tasks: 12 (limit: 18768)
     Memory: 823.6M
        CPU: 2h 8min 34.013s
     CGroup: /system.slice/fintech-api.service
             └─2451 node /home/ubuntu/api-server/app.js

Jan 15 14:18:02 finance-api-01 node[2451]: [INFO] GET /api/v2/accounts/health - 200 OK (12ms)
Jan 15 14:20:17 finance-api-01 node[2451]: [INFO] POST /api/v2/transactions - 200 OK (45ms)
Jan 15 14:21:05 finance-api-01 node[2451]: [INFO] GET /api/v2/balance/check - 200 OK (8ms)
```

### nginx.service

Output of `systemctl status nginx`:
```
● nginx.service - A high performance web server and a reverse proxy server
     Loaded: loaded (/lib/systemd/system/nginx.service; enabled; vendor preset: enabled)
     Active: active (running) since Wed 2023-11-29 10:59:41 UTC; 47 days ago
       Docs: man:nginx(8)
   Main PID: 1245 (nginx)
      Tasks: 3 (limit: 18768)
     Memory: 8.4M
        CPU: 1min 12.803s
     CGroup: /system.slice/nginx.service
             ├─1245 nginx: master process /usr/sbin/nginx -g daemon on; master_process on;
             ├─1246 nginx: worker process
             └─1247 nginx: worker process
```

### postgresql.service

Output of `systemctl status postgresql`:
```
● postgresql.service - PostgreSQL RDBMS
     Loaded: loaded (/lib/systemd/system/postgresql.service; enabled; vendor preset: enabled)
     Active: active (exited) since Wed 2023-11-29 10:59:38 UTC; 47 days ago
   Main PID: (code=exited, status=0/SUCCESS)
        CPU: 3ms
     CGroup: /system.slice/postgresql.service
             └─postgresql@15-main.service
               ├─1047 /usr/lib/postgresql/15/bin/postgres -D /var/lib/postgresql/15...
               ├─1089 postgres: 15/main: checkpointer
               ├─1090 postgres: 15/main: background writer
               ├─1091 postgres: 15/main: walwriter
               ├─1092 postgres: 15/main: autovacuum launcher
               ├─1093 postgres: 15/main: logical replication launcher
               └─1094 postgres: 15/main: api_service fintech_prod 10.0.1.15(42834) idle
```

### redis-server.service

Output of `systemctl status redis-server`:
```
● redis-server.service - Advanced key-value store
     Loaded: loaded (/lib/systemd/system/redis-server.service; enabled; vendor preset: enabled)
     Active: active (running) since Wed 2023-11-29 10:59:40 UTC; 47 days ago
       Docs: http://redis.io/documentation, man:redis-server(1)
   Main PID: 1120 (redis-server)
     Status: "Ready to accept connections"
      Tasks: 5 (limit: 18768)
     Memory: 55.6M
        CPU: 3min 41.422s
     CGroup: /system.slice/redis-server.service
             └─1120 /usr/bin/redis-server 10.0.1.15:6379
```

## Cron Jobs

Output of `crontab -l`:
```
# FinTech Corp - ubuntu crontab
# m h  dom mon dow   command
0 3 * * * /home/ubuntu/backups/backup_db.sh >> /var/log/fintech/backup.log 2>&1
30 3 * * * /home/ubuntu/backups/backup_configs.sh >> /var/log/fintech/backup.log 2>&1
*/5 * * * * /usr/bin/curl -sf http://10.0.1.15:3000/api/v2/health > /dev/null
```

Output of `ls /etc/cron.d/`:
```
e2scrub_all  fintech-maintenance  logrotate  sysstat
```

Output of `cat /etc/cron.d/fintech-maintenance`:
```
# FinTech Corp scheduled maintenance tasks
SHELL=/bin/sh
PATH=/usr/local/sbin:/usr/local/bin:/sbin:/bin:/usr/sbin:/usr/bin
MAILTO=""

# Database vacuum every Sunday at 1 AM
0 1 * * 0 postgres /usr/lib/postgresql/15/bin/vacuumdb -a -z >> /var/log/postgresql/vacuum.log 2>&1

# Log rotation for fintech logs
0 0 * * * root /usr/sbin/logrotate /etc/logrotate.d/fintech
```

## Docker

Output of `docker ps`:
```
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```
(No Docker containers currently running on this host)

Output of `docker images`:
```
REPOSITORY                TAG       IMAGE ID       CREATED        SIZE
fintech-corp/api-server   1.7.3     a1b2c3d4e5f6   3 weeks ago    892MB
fintech-corp/api-server   1.7.2     b2c3d4e5f6a7   6 weeks ago    887MB
node                      18-slim   c3d4e5f6a7b8   2 months ago   244MB
```

## PM2 Process Manager

Output of `pm2 status`:
```
┌────┬────────────────┬──────────┬──────┬───────────┬──────────┬──────────┐
│ id │ name           │ mode     │ ↺    │ status    │ cpu      │ memory   │
├────┼────────────────┼──────────┼──────┼───────────┼──────────┼──────────┤
│ 0  │ fintech-api    │ cluster  │ 0    │ online    │ 0.3%     │ 207.4mb  │
│ 1  │ fintech-api    │ cluster  │ 0    │ online    │ 0.1%     │ 198.7mb  │
│ 2  │ fintech-api    │ cluster  │ 0    │ online    │ 0.2%     │ 212.1mb  │
│ 3  │ fintech-api    │ cluster  │ 0    │ online    │ 0.0%     │ 204.9mb  │
└────┴────────────────┴──────────┴──────┴───────────┴──────────┴──────────┘
```
