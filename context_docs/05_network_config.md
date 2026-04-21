# Network Configuration — finance-api-01

## Network Interfaces

Output of `ip addr` / `ip a`:
```
1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN group default qlen 1000
    link/loopback 00:00:00:00:00:00 brd 00:00:00:00:00:00
    inet 127.0.0.1/8 scope host lo
       valid_lft forever preferred_lft forever
    inet6 ::1/128 scope host
       valid_lft forever preferred_lft forever
2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc mq state UP group default qlen 1000
    link/ether 00:1a:2b:3c:4d:5e brd ff:ff:ff:ff:ff:ff
    inet 10.0.1.15/24 brd 10.0.1.255 scope global eth0
       valid_lft forever preferred_lft forever
    inet6 fe80::21a:2bff:fe3c:4d5e/64 scope link
       valid_lft forever preferred_lft forever
```

Output of `ifconfig` (legacy):
```
eth0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 10.0.1.15  netmask 255.255.255.0  broadcast 10.0.1.255
        inet6 fe80::21a:2bff:fe3c:4d5e  prefixlen 64  scopeid 0x20<link>
        ether 00:1a:2b:3c:4d:5e  txqueuelen 1000  (Ethernet)
        RX packets 94083621  bytes 187234876543 (187.2 GB)
        TX packets 72134892  bytes 143928471239 (143.9 GB)

lo: flags=73<UP,LOOPBACK,RUNNING>  mtu 65536
        inet 127.0.0.1  netmask 255.0.0.0
        inet6 ::1  prefixlen 128  scopeid 0x10<host>
        loop  txqueuelen 1000  (Local Loopback)
```

## Routing Table

Output of `ip route` / `route -n`:
```
default via 10.0.1.1 dev eth0 proto dhcp src 10.0.1.15 metric 100
10.0.0.0/16 via 10.0.1.1 dev eth0
10.0.1.0/24 dev eth0 proto kernel scope link src 10.0.1.15
```

Output of `route -n`:
```
Kernel IP routing table
Destination     Gateway         Genmask         Flags Metric Ref    Use Iface
0.0.0.0         10.0.1.1        0.0.0.0         UG    100    0        0 eth0
10.0.0.0        10.0.1.1        255.255.0.0     UG    100    0        0 eth0
10.0.1.0        0.0.0.0         255.255.255.0   U     100    0        0 eth0
```

## DNS Configuration

Output of `cat /etc/resolv.conf`:
```
# This is /run/systemd/resolve/stub-resolv.conf managed by man:systemd-resolved(8).
nameserver 10.0.0.53
nameserver 8.8.8.8
search internal.fintech-corp.com fintech-corp.com
```

## Open Ports / Active Connections

Output of `ss -tulpn`:
```
Netid  State   Recv-Q  Send-Q    Local Address:Port    Peer Address:Port  Process
udp    UNCONN  0       0               0.0.0.0:68             0.0.0.0:*   users:(("dhclient",pid=755,fd=7))
tcp    LISTEN  0       511             0.0.0.0:80             0.0.0.0:*   users:(("nginx",pid=1245,fd=6))
tcp    LISTEN  0       511             0.0.0.0:443            0.0.0.0:*   users:(("nginx",pid=1245,fd=8))
tcp    LISTEN  0       128             0.0.0.0:22             0.0.0.0:*   users:(("sshd",pid=1203,fd=3))
tcp    LISTEN  0       4096        10.0.1.15:3000             0.0.0.0:*   users:(("node",pid=2451,fd=23))
tcp    LISTEN  0       4096        10.0.1.15:6379             0.0.0.0:*   users:(("redis-server",pid=1120,fd=6))
tcp    LISTEN  0       200         10.0.1.15:5432             0.0.0.0:*   users:(("postgres",pid=1047,fd=7))
tcp    LISTEN  0       511                  *:80                    *:*   users:(("nginx",pid=1245,fd=7))
tcp    LISTEN  0       511                  *:443                   *:*   users:(("nginx",pid=1245,fd=9))
```

Output of `netstat -tulpn` (same as ss, legacy format):
```
Proto Recv-Q Send-Q Local Address           Foreign Address         State       PID/Program name
tcp        0      0 0.0.0.0:22              0.0.0.0:*               LISTEN      1203/sshd
tcp        0      0 0.0.0.0:80              0.0.0.0:*               LISTEN      1245/nginx
tcp        0      0 0.0.0.0:443             0.0.0.0:*               LISTEN      1245/nginx
tcp        0      0 10.0.1.15:3000          0.0.0.0:*               LISTEN      2451/node
tcp        0      0 10.0.1.15:5432          0.0.0.0:*               LISTEN      1047/postgres
tcp        0      0 10.0.1.15:6379          0.0.0.0:*               LISTEN      1120/redis-server
```

## Firewall (UFW)

Output of `sudo ufw status verbose`:
```
Status: active
Logging: on (low)
Default: deny (incoming), allow (outgoing), disabled (routed)
New profiles: skip

To                         Action      From
--                         ------      ----
22/tcp                     ALLOW IN    Anywhere
80/tcp                     ALLOW IN    Anywhere
443/tcp                    ALLOW IN    Anywhere
3000/tcp                   ALLOW IN    10.0.0.0/16
5432/tcp                   ALLOW IN    10.0.0.0/16
6379/tcp                   ALLOW IN    10.0.0.0/16
22/tcp (v6)                ALLOW IN    Anywhere (v6)
80/tcp (v6)                ALLOW IN    Anywhere (v6)
443/tcp (v6)               ALLOW IN    Anywhere (v6)
```

## Network Statistics

Output of `cat /proc/net/dev`:
```
Inter-|   Receive                                                |  Transmit
 face |bytes    packets errs drop fifo frame compressed multicast|bytes    packets errs drop fifo colls carrier compressed
    lo:  2548234   18943    0    0    0     0          0         0  2548234   18943    0    0    0     0       0          0
  eth0:187234876543 94083621    0    0    0     0          0    124839 143928471239 72134892    0    0    0     0       0          0
```

## nmap scan (what attacker might see from outside)

```
PORT     STATE SERVICE    VERSION
22/tcp   open  ssh        OpenSSH 8.9p1 Ubuntu 3ubuntu0.6 (Ubuntu Linux; protocol 2.0)
80/tcp   open  http       nginx 1.24.0
443/tcp  open  https      nginx 1.24.0
```
