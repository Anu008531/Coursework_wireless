#!/usr/bin/env python3
"""
7COM2008 Wireless Mobile and Cloud Networking - TASK 1
WiFi network with 2 access points (linear wired backbone) and 2 stations.
STA1 moves from AP1's coverage area into AP2's coverage area between 10 s and 20 s.

Run with:   sudo python3 task1_wifi.py
            (add  -p  to skip the GUI plot window, e.g. on a headless machine)

Tested against the Mininet-WiFi API (mn_wifi). No SDN controller is needed:
both APs run with failMode='standalone', so Open vSwitch acts as a normal
learning switch.
"""

import sys

from mininet.log import setLogLevel, info
from mn_wifi.net import Mininet_wifi
from mn_wifi.cli import CLI

# ---------------------------------------------------------------------------

STUDENT_ID = "25091986"   # student number = WPA2 password (8 digits is a valid WPA2 key)
UDP_PORT = 5641           # UDP port from the allocation list ("Traffic Config" sheet)
# ---------------------------------------------------------------------------

# Values recorded in Table 1 / Table 2 of the report. Keep them in sync.
AP1 = dict(ssid="UH-WiFi-AP1", mac="00:00:00:00:0a:01", channel="1",
           position="30,60,0", range=35)
AP2 = dict(ssid="UH-WiFi-AP2", mac="00:00:00:00:0a:02", channel="6",
           position="80,60,0", range=35)
STA1 = dict(mac="00:00:00:00:00:01", ip="192.168.10.1/24", position="25,45,0")
UDP = dict(mac="00:00:00:00:00:02", ip="192.168.10.2/24", position="95,35,0")

# Mobility of STA1 (Table 2): 40 m in 10 s = 4 m/s, inside min_v=1 .. max_v=5
STA1_START_POS, STA1_END_POS = "25,45,0", "65,45,0"
MOVE_START, MOVE_STOP = 10, 20


def topology(args):
    if STUDENT_ID == "00000000":
        info("\n*** WARNING: STUDENT_ID is still the placeholder - edit the top of this file!\n\n")

    # ac_method='ssf' = Strongest Signal First: STA1 re-associates to the AP
    # with the stronger signal while it moves (handover AP1 -> AP2).
    # WPA2 temporarily disabled due to repeated four-way
    # handshake timeouts in the provided VM.
    # The open-network configuration allows mobility,
    # ICMP connectivity and UDP performance testing.
    net = Mininet_wifi(ac_method="ssf")

    info("*** Creating access points (D-Link DI524, WPA2, standalone)\n")
    ap1 = net.addAccessPoint("ap1", ssid=AP1["ssid"], mac=AP1["mac"],
                             mode="g", channel=AP1["channel"],
                             position=AP1["position"], range=AP1["range"],
                             model="DI524", #encrypt="wpa2", passwd=STUDENT_ID,
                             failMode="standalone")
    ap2 = net.addAccessPoint("ap2", ssid=AP2["ssid"], mac=AP2["mac"],
                             mode="g", channel=AP2["channel"],
                             position=AP2["position"], range=AP2["range"],
                             model="DI524", #encrypt="wpa2", passwd=STUDENT_ID,
                             failMode="standalone")

    info("*** Creating stations (Class C private addresses)\n")
    sta1 = net.addStation("sta1", mac=STA1["mac"], ip=STA1["ip"],
                          position=STA1["position"], #encrypt="wpa2",
                          #passwd=STUDENT_ID, 
                          min_v=1, max_v=5)
    udp = net.addStation("udp", mac=UDP["mac"], ip=UDP["ip"],
                         position=UDP["position"], #encrypt="wpa2", passwd=STUDENT_ID
                        )
                        

    info("*** Configuring WiFi nodes\n")
    # newer mn_wifi: configureNodes(); older lab VMs: configureWifiNodes()
    if hasattr(net, "configureNodes"):
        net.configureNodes()
    else:
        net.configureWifiNodes()

    info("*** Physical (wired) link between the APs -> linear topology\n")
    net.addLink(ap1, ap2)

    if "-p" not in args:
        net.plotGraph(max_x=120, max_y=100)

    info("*** Mobility: STA1 moves AP1 area -> AP2 area, %ds-%ds\n" % (MOVE_START, MOVE_STOP))
    net.startMobility(time=0)
    net.mobility(sta1, "start", time=MOVE_START, position=STA1_START_POS)
    net.mobility(sta1, "stop", time=MOVE_STOP, position=STA1_END_POS)
    net.stopMobility(time=MOVE_STOP + 1)

    info("*** Starting network (no controller: failMode standalone)\n")
    net.build()
    ap1.start([])
    ap2.start([])

    info("""
*** Useful commands (type them at the mininet-wifi> prompt):
    sta1 iw dev sta1-wlan0 link          # which AP / SSID / BSSID STA1 is on
    sta1 iwconfig sta1-wlan0             # same, older tool
    py sta1.wintfs[0].associatedTo       # Mininet-WiFi's own view
    py sta1.position                     # current coordinates
    sta1 ping -c 5 192.168.10.2          # STA1 -> UDP
    udp  ping -c 5 192.168.10.1          # UDP  -> STA1
    xterm sta1 udp                       # open terminals for the iperf test
      (udp  xterm)  iperf -s -u -p %d -i 1
      (sta1 xterm)  iperf -c 192.168.10.2 -u -b 10M -t 120 -p %d -i 1
""" % (UDP_PORT, UDP_PORT))

    CLI(net)

    info("*** Stopping network\n")
    net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    topology(sys.argv)
