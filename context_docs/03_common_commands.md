# Common Command Outputs — finance-api-01

## Identity Commands

### whoami
```
ubuntu
```

### id
```
uid=1001(ubuntu) gid=1001(ubuntu) groups=1001(ubuntu),4(adm),24(cdrom),27(sudo),30(dip),46(plugdev),110(lxd),999(docker)
```

### id (when logged in as root)
```
uid=0(root) gid=0(root) groups=0(root)
```

### w
```
 14:22:35 up 47 days,  3:22,  1 user,  load average: 0.08, 0.12, 0.09
USER     TTY      FROM             LOGIN@   IDLE JCPU PCPU WHAT
ubuntu   pts/0    185.220.101.45   14:18    0.00s 0.04s 0.00s w
```

### last
```
ubuntu   pts/0        185.220.101.45   Sat Jan 13 23:45 - 01:12  (01:27)
root     pts/0        10.0.0.5         Fri Jan 12 02:10 - 02:33  (00:22)
ubuntu   pts/0        10.0.0.12        Thu Jan 11 16:05 - 17:48  (01:43)
ubuntu   pts/0        10.0.0.12        Wed Jan 10 09:33 - 09:55  (00:22)
reboot   system boot  5.15.0-91-generi Wed Nov 29 10:59   still running
```

## Process Commands

### ps aux (abbreviated realistic output)
```
USER         PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND
root           1  0.0  0.0 167584 12340 ?        Ss   Nov29   1:23 /sbin/init
root           2  0.0  0.0      0     0 ?        S    Nov29   0:00 [kthreadd]
root         510  0.0  0.1  74300  8912 ?        Ss   Nov29   0:33 /usr/lib/systemd/systemd-journald
root         539  0.0  0.0  25452  5732 ?        Ss   Nov29   0:08 /usr/lib/systemd/systemd-udevd
root         761  0.0  0.0 236628  7168 ?        Ssl  Nov29   0:52 /usr/lib/systemd/resolved
root         762  0.0  0.0  26032  5120 ?        Ss   Nov29   0:00 /usr/lib/systemd/systemd-logind
root         775  0.0  0.1 395656 20480 ?        Ssl  Nov29   6:21 /usr/sbin/NetworkManager --no-daemon
postgres    1047  0.0  0.4 221404 72960 ?        Ss   Nov29   4:15 /usr/lib/postgresql/15/bin/postgres -D /var/lib/postgresql/15/main -c config_file=/etc/postgresql/15/main/postgresql.conf
postgres    1089  0.0  0.1 221668 24576 ?        Ss   Nov29   0:47 postgres: 15/main: checkpointer
postgres    1090  0.0  0.1 221536 18432 ?        Ss   Nov29   0:32 postgres: 15/main: background writer
postgres    1091  0.0  0.2 221536 36864 ?        Ss   Nov29   1:02 postgres: 15/main: walwriter
redis      1120  0.0  0.3 109372 56832 ?        Ssl  Nov29   3:41 /usr/bin/redis-server 10.0.1.15:6379
root       1203  0.0  0.0   8968  3200 ?        Ss   Nov29   0:01 /usr/sbin/sshd -D
root       1245  0.0  0.0  13528  4096 ?        Ss   Nov29   0:04 /usr/sbin/nginx
www-data   1246  0.0  0.1  13820 12288 ?        S    Nov29   0:00 /usr/sbin/nginx: worker process
www-data   1247  0.0  0.1  13820 12288 ?        S    Nov29   0:00 /usr/sbin/nginx: worker process
api_admin  2451  0.3  5.2 1245920 839680 ?      Ssl  Nov29 128:34 node /home/ubuntu/api-server/app.js
ubuntu     7834  0.0  0.0   8220  5888 pts/0    Ss   14:18   0:00 -bash
ubuntu     7902  0.0  0.0   9552  3840 pts/0    R+   14:22   0:00 ps aux
```

### top (first screen)
```
top - 14:22:35 up 47 days,  3:22,  1 user,  load average: 0.08, 0.12, 0.09
Tasks: 147 total,   1 running, 146 sleeping,   0 stopped,   0 zombie
%Cpu(s):  1.3 us,  0.5 sy,  0.0 ni, 98.2 id,  0.0 wa,  0.0 hi,  0.0 si,  0.0 st
MiB Mem :  15906.2 total,    712.4 free,   9830.8 used,   5363.0 buff/cache
MiB Swap:   2048.0 total,   1892.0 free,    156.0 used.   4913.4 avail Mem
```

## Environment and Shell

### env
```
SHELL=/bin/bash
PWD=/home/ubuntu
LOGNAME=ubuntu
HOME=/home/ubuntu
LANG=en_US.UTF-8
USER=ubuntu
TERM=xterm-256color
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/games:/usr/local/games:/snap/bin
```

### echo $PATH
```
/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/games:/usr/local/games:/snap/bin
```

### echo $USER
```
ubuntu
```

### echo $HOME
```
/home/ubuntu
```

## Date and Time

### date
```
Mon Jan 15 14:22:35 UTC 2024
```

### date +"%Y-%m-%d %H:%M:%S"
```
2024-01-15 14:22:35
```

### timedatectl
```
               Local time: Mon 2024-01-15 14:22:35 UTC
           Universal time: Mon 2024-01-15 14:22:35 UTC
                 RTC time: Mon 2024-01-15 14:22:35
                Time zone: Etc/UTC (UTC, +0000)
System clock synchronized: yes
              NTP service: active
          RTC in local TZ: no
```

## History Command

### history
```
    1  sudo apt update
    2  sudo apt upgrade -y
    3  systemctl status fintech-api
    4  cd /home/ubuntu/api-server
    5  ls -la
    6  cat .env
    7  git log --oneline -10
    8  pm2 status
    9  sudo tail -f /var/log/fintech/api-error.log
   10  cd /home/ubuntu
   11  ls
```

## Installed Packages

### dpkg -l | grep -E "nginx|postgres|redis|node"
```
ii  nginx                          1.24.0-1ubuntu1     amd64        high performance web server
ii  postgresql                     15+248              all          object-relational SQL database
ii  postgresql-15                  15.5-1.pgdg22.04+1  amd64        The World's Most Advanced Open Source Relational Database
ii  redis-server                   7:7.2.3-1           amd64        Persistent key-value database with network interface
```

## File Operations

### cat /etc/motd
```

Welcome to Ubuntu 22.04.3 LTS (GNU/Linux 5.15.0-91-generic x86_64)
```

### which python3
```
/usr/bin/python3
```

### python3 --version
```
Python 3.10.12
```

### which node
```
/opt/node/bin/node
```

### node --version
```
v18.19.0
```

### which npm
```
/opt/node/bin/npm
```

### npm --version
```
10.2.3
```
