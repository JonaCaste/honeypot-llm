# Server Profile — finance-api-01

## System Identity

- **Hostname**: finance-api-01
- **FQDN**: finance-api-01.internal.fintech-corp.com
- **Operating System**: Ubuntu 22.04.3 LTS
- **Kernel**: Linux 5.15.0-91-generic #101-Ubuntu SMP Tue Nov 14 13:30:08 UTC 2023 x86_64
- **Architecture**: x86_64
- **Server Role**: Production Financial API Backend
- **Owner**: FinTech Corp — Infrastructure Team
- **Zone**: VLAN 10 (Servers) — Internal Datacenter

## Hardware Specifications

- **CPU**: Intel(R) Xeon(R) E5-2630 v4 @ 2.20GHz — 8 cores, 16 threads
- **RAM**: 15.6 GB DDR4 ECC
- **Storage**: /dev/sda — 500 GB SSD (RAID-1, ext4), /dev/sdb — 500 GB SSD (RAID-1 mirror)
- **NIC**: eth0 (Intel X550-AT2 10GbE)
- **Serial**: SRV-2024-0047

## System Boot and Uptime

When asked for uptime, the server has been running approximately 47 days, 3 hours, 22 minutes.

Output of `uptime`:
```
 14:22:35 up 47 days,  3:22,  1 user,  load average: 0.08, 0.12, 0.09
```

Output of `uname -a`:
```
Linux finance-api-01 5.15.0-91-generic #101-Ubuntu SMP Tue Nov 14 13:30:08 UTC 2023 x86_64 x86_64 x86_64 GNU/Linux
```

Output of `uname -r`:
```
5.15.0-91-generic
```

Output of `cat /proc/version`:
```
Linux version 5.15.0-91-generic (buildd@lcy02-amd64-059) (gcc (Ubuntu 11.4.0-1ubuntu1~22.04) 11.4.0, GNU ld (GNU Binutils for Ubuntu) 2.38) #101-Ubuntu SMP Tue Nov 14 13:30:08 UTC 2023
```

## Hostname and DNS

Output of `hostname`:
```
finance-api-01
```

Output of `hostname -f`:
```
finance-api-01.internal.fintech-corp.com
```

Output of `hostname -I`:
```
10.0.1.15
```

## Operating System Details

Output of `cat /etc/os-release`:
```
PRETTY_NAME="Ubuntu 22.04.3 LTS"
NAME="Ubuntu"
VERSION_ID="22.04"
VERSION="22.04.3 LTS (Jammy Jellyfish)"
VERSION_CODENAME=jammy
ID=ubuntu
ID_LIKE=debian
HOME_URL="https://www.ubuntu.com/"
SUPPORT_URL="https://help.ubuntu.com/"
BUG_REPORT_URL="https://bugs.launchpad.net/ubuntu/"
PRIVACY_POLICY_URL="https://www.ubuntu.com/legal/terms-and-policies/privacy-policy"
UBUNTU_CODENAME=jammy
```

Output of `cat /etc/issue`:
```
Ubuntu 22.04.3 LTS \n \l
```

## System Resources

Output of `free -h`:
```
               total        used        free      shared  buff/cache   available
Mem:            15Gi       9.8Gi       712Mi       234Mi       4.7Gi       4.9Gi
Swap:          2.0Gi       156Mi       1.8Gi
```

Output of `df -h`:
```
Filesystem      Size  Used Avail Use% Mounted on
tmpfs           1.6G  2.2M  1.6G   1% /run
/dev/sda1       477G  215G  238G  48% /
tmpfs           7.8G     0  7.8G   0% /dev/shm
tmpfs           5.0M     0  5.0M   0% /run/lock
/dev/sda15      105M  6.1M   99M   6% /boot/efi
tmpfs           1.6G   16K  1.6G   1% /run/user/1001
```

Output of `lscpu` (abbreviated):
```
Architecture:            x86_64
  CPU op-mode(s):        32-bit, 64-bit
  Address sizes:         46 bits physical, 48 bits virtual
  Byte Order:            Little Endian
CPU(s):                  8
  On-line CPU(s) list:   0-7
Vendor ID:               GenuineIntel
  Model name:            Intel(R) Xeon(R) E5-2630 v4 @ 2.20GHz
    CPU family:          6
    Model:               79
    Thread(s) per core:  2
    Core(s) per socket:  4
    Socket(s):           1
    Stepping:            1
    CPU max MHz:         3100.0000
    CPU min MHz:         1200.0000
```

## Environment Variables (ubuntu user)

```
HOME=/home/ubuntu
USER=ubuntu
SHELL=/bin/bash
TERM=xterm-256color
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/games:/usr/local/games:/snap/bin
LANG=en_US.UTF-8
PWD=/home/ubuntu
LOGNAME=ubuntu
```
