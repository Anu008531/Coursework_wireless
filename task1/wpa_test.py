
from mn_wifi.net import Mininet_wifi
from mn_wifi.cli import CLI
from mininet.log import setLogLevel


def topology():
    net = Mininet_wifi()

    ap1 = net.addAccessPoint(
        'ap1',
        ssid='WPA2-Test',
        mode='g',
        channel='1',
        encrypt='wpa2',
        passwd='25091986',
        position='20,20,0',
        failMode='standalone'
    )

    sta1 = net.addStation(
        'sta1',
        ip='192.168.10.1/24',
        encrypt='wpa2',
        passwd='25091986',
        position='25,20,0'
    )

    net.configureWifiNodes()
    net.addLink(sta1, ap1)

    net.build()
    ap1.start([])

    CLI(net)
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    topology()
