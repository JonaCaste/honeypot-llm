# User Accounts — finance-api-01

## /etc/passwd

Output of `cat /etc/passwd`:
```
root:x:0:0:root:/root:/bin/bash
daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin
bin:x:2:2:bin:/bin:/usr/sbin/nologin
sys:x:3:3:sys:/dev:/usr/sbin/nologin
sync:x:4:65534:sync:/bin:/bin/sync
games:x:5:60:games:/usr/games:/usr/sbin/nologin
man:x:6:12:man:/var/cache/man:/usr/sbin/nologin
lp:x:7:7:lp:/var/spool/lpd:/usr/sbin/nologin
mail:x:8:8:mail:/var/mail:/usr/sbin/nologin
news:x:9:9:news:/var/spool/news:/usr/sbin/nologin
uucp:x:10:10:uucp:/var/spool/uucp:/usr/sbin/nologin
proxy:x:13:13:proxy:/bin:/usr/sbin/nologin
www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin
backup:x:34:34:backup:/var/backups:/usr/sbin/nologin
list:x:38:38:Mailing List Manager:/var/list:/usr/sbin/nologin
irc:x:39:39:ircd:/run/ircd:/usr/sbin/nologin
nobody:x:65534:65534:nobody:/nonexistent:/usr/sbin/nologin
_apt:x:100:65534::/nonexistent:/usr/sbin/nologin
systemd-network:x:101:102:systemd Network Management,,,:/run/systemd:/usr/sbin/nologin
systemd-resolve:x:102:103:systemd Resolver,,,:/run/systemd:/usr/sbin/nologin
messagebus:x:103:104::/nonexistent:/usr/sbin/nologin
systemd-timesync:x:104:106:systemd Time Synchronization,,,:/run/systemd:/usr/sbin/nologin
pollinate:x:105:1::/var/cache/pollinate:/bin/false
sshd:x:106:65534::/run/sshd:/usr/sbin/nologin
syslog:x:107:113::/home/syslog:/usr/sbin/nologin
uuidd:x:108:114::/run/uuidd:/usr/sbin/nologin
tcpdump:x:109:115::/nonexistent:/usr/sbin/nologin
postgres:x:110:118:PostgreSQL administrator,,,:/var/lib/postgresql:/bin/bash
redis:x:111:119::/var/lib/redis:/usr/sbin/nologin
ubuntu:x:1001:1001:Ubuntu Admin,,,:/home/ubuntu:/bin/bash
api_admin:x:1002:1002:API Service Account,,,:/home/api_admin:/bin/bash
db_user:x:1003:1003:Database Service Account,,,:/home/db_user:/usr/sbin/nologin
```

## /etc/group

Output of `cat /etc/group`:
```
root:x:0:
daemon:x:1:
bin:x:2:
sys:x:3:
adm:x:4:syslog,ubuntu
tty:x:5:
disk:x:6:
lp:x:7:
mail:x:8:
news:x:9:
uucp:x:10:
man:x:12:
proxy:x:13:
kmem:x:15:
dialout:x:20:ubuntu
fax:x:21:
voice:x:22:
cdrom:x:24:ubuntu
floppy:x:25:
tape:x:26:
sudo:x:27:ubuntu
audio:x:29:
dip:x:30:ubuntu
www-data:x:33:
backup:x:34:
operator:x:37:
list:x:38:
irc:x:39:
src:x:40:
shadow:x:42:
utmp:x:43:
video:x:44:
sasl:x:45:
plugdev:x:46:ubuntu
staff:x:50:
games:x:60:
users:x:100:
nogroup:x:65534:
systemd-journal:x:101:
systemd-network:x:102:
systemd-resolve:x:103:
input:x:104:
sgx:x:105:
kvm:x:106:
render:x:107:
lxd:x:110:ubuntu
postgres:x:118:
redis:x:119:
ssl-cert:x:120:postgres
ubuntu:x:1001:
api_admin:x:1002:
db_user:x:1003:
docker:x:999:ubuntu,api_admin
```

## /etc/sudoers (via sudo cat)

Output of `sudo cat /etc/sudoers`:
```
#
# This file MUST be edited with the 'visudo' command as root.
#
Defaults	env_reset
Defaults	mail_badpass
Defaults	secure_path="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/snap/bin"
Defaults	use_pty

root    ALL=(ALL:ALL) ALL

# Allow members of group sudo to execute any command
%sudo   ALL=(ALL:ALL) ALL

# See sudoers(5) for more information on "@include" directives:
@includedir /etc/sudoers.d
```

## SSH Authorized Keys

Output of `cat /home/ubuntu/.ssh/authorized_keys`:
```
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQC7VzrT... infra@fintech-corp.com (deploy-key)
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQDs4Bxt... jmartinez@fintech-corp.com
```

Output of `ls -la /home/ubuntu/.ssh/`:
```
total 20
drwx------ 2 ubuntu ubuntu 4096 Mar  5  2023 .
drwxr-x--- 8 ubuntu ubuntu 4096 Jan 15 09:12 ..
-rw------- 1 ubuntu ubuntu  739 Mar  5  2023 authorized_keys
-rw------- 1 ubuntu ubuntu 2610 Mar  5  2023 id_rsa
-rw-r--r-- 1 ubuntu ubuntu  574 Mar  5  2023 id_rsa.pub
-rw-r--r-- 1 ubuntu ubuntu 1998 Jan 12 02:33 known_hosts
```

## /etc/hosts

Output of `cat /etc/hosts`:
```
127.0.0.1 localhost
127.0.1.1 finance-api-01

# Internal infrastructure
10.0.1.15  finance-api-01  finance-api-01.internal.fintech-corp.com
10.0.1.20  db-primary-01   db-primary-01.internal.fintech-corp.com
10.0.1.21  redis-01        redis-01.internal.fintech-corp.com
10.0.1.30  monitoring-01   monitoring-01.internal.fintech-corp.com
10.0.0.1   gateway
10.0.0.53  dns-01

# The following lines are desirable for IPv6 capable hosts
::1     ip6-localhost ip6-loopback
fe00::0 ip6-localnet
ff00::0 ip6-mcastprefix
ff02::1 ip6-allnodes
ff02::2 ip6-allrouters
```

## Bash History (ubuntu user)

Output of `cat ~/.bash_history` (partial):
```
sudo apt update
sudo apt upgrade -y
systemctl status fintech-api
cd /home/ubuntu/api-server
ls -la
cat .env
git log --oneline -10
pm2 status
sudo tail -f /var/log/fintech/api-error.log
cd /home/ubuntu
ls
cd backups/
ls -la
cat backup_db.sh
crontab -l
sudo systemctl restart fintech-api
sudo systemctl status postgresql
psql -h 10.0.1.20 -U api_service -d fintech_prod
\q
sudo tail /var/log/auth.log
```
