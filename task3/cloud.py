#!/usr/bin/env python3
"""
7COM2008 Wireless Mobile and Cloud Networking - TASK 3
Emulating access to a cloud-hosted (render.com) static website.

  h1 ---\
         s1 ---- s2 ---- s3 ---- nat0 ---- (real host NIC) ---- Internet / render.com
  h2 ---/

  3 switches + 2 hosts. nat0 is Mininet's NAT node: it runs in the root
  namespace, does IP forwarding + iptables MASQUERADE, and is the default
  gateway of h1 and h2, so they can reach the Internet.

Run with:   sudo python3 task3_cloud.py
Then:       mininet> xterm h1
            (h1 xterm) lynx https://YOUR-SITE.onrender.com
"""

import os

from mininet.net import Mininet
from mininet.node import OVSSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info

# ---------------------------------------------------------------------------
# >>> CHANGE THIS to the URL render.com gives you <<<
SITE_URL = "https://uh-campus-network.onrender.com"
# ---------------------------------------------------------------------------

SUBNET = "10.0.0.0/24"
DNS_SERVER = "8.8.8.8"
RESOLV = "/etc/resolv.conf"


class ResolvFix:
    """Mininet hosts share the root file system but NOT the root network
    namespace. On Ubuntu /etc/resolv.conf points at 127.0.0.53
    (systemd-resolved), which h1 cannot reach from its own namespace, so
    names like *.onrender.com would not resolve. We temporarily point the
    resolver at a public DNS server and put the original back on exit."""

    def __init__(self):
        self.was_link = os.path.islink(RESOLV)
        self.link_target = os.readlink(RESOLV) if self.was_link else None
        with open(RESOLV) as f:
            self.original = f.read()

    def apply(self):
        if "127.0.0.53" not in self.original:
            info("*** resolv.conf does not use 127.0.0.53 - leaving it alone\n")
            return
        info("*** Temporarily setting nameserver %s in %s\n" % (DNS_SERVER, RESOLV))
        if self.was_link:
            os.remove(RESOLV)
        with open(RESOLV, "w") as f:
            f.write("# temporary - task3_cloud.py\nnameserver %s\n" % DNS_SERVER)

    def restore(self):
        if "127.0.0.53" not in self.original:
            return
        info("*** Restoring original %s\n" % RESOLV)
        os.remove(RESOLV)
        if self.was_link:
            os.symlink(self.link_target, RESOLV)
        else:
            with open(RESOLV, "w") as f:
                f.write(self.original)


def main():
    # No SDN controller: switches run as standalone learning switches.
    net = Mininet(controller=None, switch=OVSSwitch, ipBase=SUBNET,
                  autoSetMacs=True)

    info("*** Adding 3 switches (standalone)\n")
    s1 = net.addSwitch("s1", failMode="standalone")
    s2 = net.addSwitch("s2", failMode="standalone")
    s3 = net.addSwitch("s3", failMode="standalone")

    info("*** Adding 2 hosts\n")
    h1 = net.addHost("h1", ip="10.0.0.1/24")
    h2 = net.addHost("h2", ip="10.0.0.2/24")

    info("*** Links: hosts -> s1 -> s2 -> s3\n")
    net.addLink(h1, s1)
    net.addLink(h2, s1)
    net.addLink(s1, s2)
    net.addLink(s2, s3)

    info("*** Adding NAT gateway on s3 (the 'cloud' edge)\n")
    # addNAT also sets 'default via 10.0.0.254' on h1 and h2
    net.addNAT(name="nat0", connect=s3, ip="10.0.0.254/24").configDefault()

    resolv = ResolvFix()
    resolv.apply()
    try:
        net.start()

        # Explicitly configure the default routes via the NAT gateway
        h1.cmd("ip route replace default via 10.0.0.254")
        h2.cmd("ip route replace default via 10.0.0.254")

        info("""
*** Network up. Try:
    h1 ip route                      # default via 10.0.0.254 (nat0)
    h1 ping -c 3 10.0.0.254          # reach the gateway
    h1 ping -c 3 8.8.8.8             # reach the Internet by IP
    h1 nslookup google.com           # DNS works
    xterm h1                         # then, inside the xterm:
        curl -I %s
        lynx %s
""" % (SITE_URL, SITE_URL))
        CLI(net)
    finally:
        net.stop()
        resolv.restore()


if __name__ == "__main__":
    setLogLevel("info")
    main()
