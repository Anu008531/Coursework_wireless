#!/usr/bin/env python3
"""
7COM2008 Wireless Mobile and Cloud Networking - TASK 2
Campus network joining the old building (Lecture Rooms A-D), the new building
(Lecture Rooms E-F) and the Server Room, in a RING topology controlled by ONOS.

  Ring:  s2(Room B) - s3(Room C) - s4(Room D) - s7(Server Room)
           - s6(Room F) - s5(Room E) - s1(Room A) - back to s2(Room B)

  One PC per lecture room (h1..h6), two servers in the server room.
  All end devices use Class B private addresses in 172.16.0.0/16.

Start ONOS first (see the guide notebook), then run:
    sudo python3 task2_onos_ring.py
Optional:  --onos-ip 192.168.56.101   if ONOS runs on another machine/VM
"""

import sys
import time

from mininet.net import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.link import TCLink
from mininet.cli import CLI
from mininet.log import setLogLevel, info

# ---------------------------------------------------------------------------
# >>> CHANGE THESE VALUES FROM THE ALLOCATION LIST BEFORE YOU RUN <<<
ASSIGNED_HOST = "h1"         # TCP client  (e.g. h1 ... h6)
ASSIGNED_SERVER = "server1"  # TCP server  ("server1" or "server2")
TCP_PORT = 1110              # your TCP port number
# ---------------------------------------------------------------------------

ONOS_IP = "127.0.0.1"
OPENFLOW_PORT = 6653
LINK_BW = 100                # Mbit/s on every link (makes the iperf result easy to interpret)

# name: (ip, mac, switch, room)  -> this is Table 3 of the report
HOSTS = {
    "h1":      ("172.16.1.1/16", "00:00:00:00:01:01", "s1", "Lecture Room A"),
    "h2":      ("172.16.1.2/16", "00:00:00:00:01:02", "s2", "Lecture Room B"),
    "h3":      ("172.16.1.3/16", "00:00:00:00:01:03", "s3", "Lecture Room C"),
    "h4":      ("172.16.1.4/16", "00:00:00:00:01:04", "s4", "Lecture Room D"),
    "h5":      ("172.16.2.5/16", "00:00:00:00:02:05", "s5", "Lecture Room E"),
    "h6":      ("172.16.2.6/16", "00:00:00:00:02:06", "s6", "Lecture Room F"),
    "server1": ("172.16.100.1/16", "00:00:00:00:64:01", "s7", "Server Room"),
    "server2": ("172.16.100.2/16", "00:00:00:00:64:02", "s7", "Server Room"),
}

# switch: (dpid, location). dpid -> ONOS device id of:<dpid>
SWITCHES = {
    "s1": ("0000000000000001", "Lecture Room A (old building)"),
    "s2": ("0000000000000002", "Lecture Room B (old building)"),
    "s3": ("0000000000000003", "Lecture Room C (old building)"),
    "s4": ("0000000000000004", "Lecture Room D (old building)"),
    "s5": ("0000000000000005", "Lecture Room E (new building)"),
    "s6": ("0000000000000006", "Lecture Room F (new building)"),
    "s7": ("0000000000000007", "Server Room"),
}

# Ring order - every switch has exactly two switch neighbours
RING = ["s2", "s3", "s4", "s7", "s6", "s5", "s1"]


def build(onos_ip):
    net = Mininet(controller=None, switch=OVSSwitch, link=TCLink,
                  autoSetMacs=False, build=False)

    info("*** Adding ONOS as remote controller %s:%d\n" % (onos_ip, OPENFLOW_PORT))
    net.addController("onos", controller=RemoteController,
                      ip=onos_ip, port=OPENFLOW_PORT)

    info("*** Adding switches (OpenFlow 1.3)\n")
    sw = {}
    for name, (dpid, _loc) in SWITCHES.items():
        sw[name] = net.addSwitch(name, dpid=dpid, protocols="OpenFlow13")

    info("*** Adding hosts and servers\n")
    for name, (ip, mac, s, _room) in HOSTS.items():
        h = net.addHost(name, ip=ip, mac=mac)
        net.addLink(h, sw[s], bw=LINK_BW)

    info("*** Building the ring: %s -> %s\n" % (" -> ".join(RING), RING[0]))
    for i, s in enumerate(RING):
        nxt = RING[(i + 1) % len(RING)]
        net.addLink(sw[s], sw[nxt], bw=LINK_BW)

    return net


def main(args):
    onos_ip = ONOS_IP
    if "--onos-ip" in args:
        onos_ip = args[args.index("--onos-ip") + 1]

    net = build(onos_ip)
    net.build()
    net.start()

    info("*** Waiting 10 s for the switches to connect to ONOS ...\n")
    time.sleep(10)

    # Ping everything once so ONOS learns every host (they then appear in the GUI).
    info("*** pingAll (first run may lose a few packets while ONOS installs flows)\n")
    net.pingAll(timeout="1")
    net.pingAll(timeout="1")

    srv_ip = HOSTS[ASSIGNED_SERVER][0].split("/")[0]
    info("""
*** Table 3 (host, IP, room, MAC):
%s
*** TCP test for your allocation (open two xterms:  xterm %s %s )
    (%s xterm)  iperf -s -p %d -i 1
    (%s xterm)  iperf -c %s -p %d -t 120 -i 1
*** Other useful commands:  pingall   net   links   dump   %s ping -c 4 %s
""" % ("\n".join("    %-8s %-16s %-16s %s" % (n, v[0], v[3], v[1]) for n, v in HOSTS.items()),
       ASSIGNED_SERVER, ASSIGNED_HOST,
       ASSIGNED_SERVER, TCP_PORT,
       ASSIGNED_HOST, srv_ip, TCP_PORT,
       ASSIGNED_HOST, srv_ip))

    CLI(net)
    net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    main(sys.argv)
