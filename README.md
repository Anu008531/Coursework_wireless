# 7COM2008 – Wireless, Mobile and Cloud Networking Coursework

This repository contains the practical files for the 7COM2008 coursework:

- **Task 1:** Wireless networking with Mininet-WiFi
- **Task 2:** Campus ring network controlled by ONOS
- **Task 3:** Mininet network with NAT access to a static website hosted on Render

> **Important:** This README documents the files currently present in this repository. Check the coursework brief, allocation sheet and teaching materials before submission. In particular, the Task 1 Python file in this upload is empty, so its exact topology and run instructions cannot yet be documented.

## Repository structure

```text
Coursework_wireless-main/
├── task1/
│   └── task_1_wifi.py
├── task2/
│   └── task_2_onos_ring.py
├── task3/
│   └── cloud.py
└── website/
    └── index.html
```

## Environment

The suggested working environment is:

- Ubuntu 22.04 LTS (64-bit) running in VMware Workstation
- VMware virtual network adapter set to NAT for internet access
- Python 3
- Mininet and Open vSwitch
- Mininet-WiFi for the wireless task
- Docker for running ONOS (Task 2)
- Git for version control
- `iperf`, `xterm`, `curl`, `lynx`, `iproute2` and DNS utilities

Suggested VMware resources for a Windows 11 laptop with 16 GB RAM:

| Resource | Suggested VM allocation |
|---|---:|
| Memory | 6 GB |
| Virtual CPU cores | 4 |
| Virtual disk | 60 GB |
| Network adapter | NAT |

Adjust these allocations if your host machine becomes slow or does not have sufficient free resources.

## Initial Ubuntu setup

Update Ubuntu:

```bash
sudo apt update
sudo apt upgrade -y
```

Install common tools:

```bash
sudo apt install -y git python3 python3-pip python3-venv \
  build-essential iperf xterm curl wget lynx net-tools \
  iproute2 dnsutils nano vim openvswitch-switch
```

Install Mininet/Mininet-WiFi according to the instructions supplied with the coursework and the official project installation guidance. Do not assume that installing ordinary Mininet alone is sufficient for Task 1.

Clone this repository:

```bash
git clone <YOUR-GITHUB-REPOSITORY-URL>
cd Coursework_wireless-main
```

If you download the repository as a ZIP instead, extract it and change into the extracted project directory.

Before starting a new Mininet experiment, clean up stale Mininet processes and network state:

```bash
sudo mn -c
```

Run the Python scripts with root privileges because they create network namespaces, switches and virtual links.

---

## Task 1 – Wireless networking (Mininet-WiFi)

**File:** `task1/task_1_wifi.py`

The uploaded `task_1_wifi.py` file is currently empty (zero lines). Therefore, the wireless topology, station/access-point names, mobility configuration, security settings, test commands and allocated UDP port cannot be confirmed from this repository alone.

Before running Task 1:

1. Obtain the completed Task 1 script and requirements from the coursework materials or teaching team.
2. Check the required Mininet-WiFi version and installation procedure.
3. Enter only the student-specific values provided in your allocation sheet.
4. Confirm the required wireless topology, WPA2/security settings, mobility scenario and UDP test parameters from the official task brief.
5. Save the completed script as `task1/task_1_wifi.py`.

Once the script is complete, run it from the repository root (the exact command may need adjustment if the coursework guide specifies a different filename or launch method):

```bash
sudo mn -c
sudo python3 task1/task_1_wifi.py
```

Do not treat this command as confirmation that Task 1 is ready: the uploaded script needs to be populated first.

---

## Task 2 – ONOS-controlled campus ring network

**File:** `task2/task_2_onos_ring.py`

The supplied script defines:

- Seven OpenFlow switches (`s1` to `s7`) in a ring.
- Six classroom hosts (`h1` to `h6`).
- Two servers (`server1` and `server2`) connected to `s7`.
- Class B private addressing from `172.16.0.0/16`.
- OpenFlow 1.3 switches.
- A remote ONOS controller at `127.0.0.1`, port `6653`.
- 100 Mbit/s configured link bandwidth.

### Configure your allocated values

Open `task2/task_2_onos_ring.py` and update the three values in the allocation section:

```python
ASSIGNED_HOST = "h4"
ASSIGNED_SERVER = "server2"
TCP_PORT = 1185
```

Replace these example/default values with the exact host, server and TCP port assigned to you. Do not use another student's allocation.

### Start ONOS

The script expects ONOS to be running and listening for OpenFlow connections on port `6653`. If your coursework guide specifies ONOS 2.7.0 in Docker, follow that guide to install and start the required ONOS image and applications.

Check that the ONOS container is running:

```bash
sudo docker ps
```

The ONOS web interface, if enabled and mapped as in your Docker configuration, is commonly accessed at:

```text
http://localhost:8181/onos/ui
```

The controller must be running before you launch the Mininet topology.

### Run the topology

From the repository root:

```bash
sudo mn -c
sudo python3 task2/task_2_onos_ring.py
```

The script waits for switches to connect to ONOS and runs `pingAll` twice so that ONOS can learn the hosts and install forwarding flows.

At the Mininet prompt, useful commands include:

```text
pingall
net
links
dump
```

### Run the TCP iperf test

The script prints the server and client xterm names, server IP and allocated TCP port. Open the two xterms using the names it prints. For example:

```text
xterm server1 h1
```

In the server xterm:

```bash
iperf -s -p <YOUR_TCP_PORT> -i 1
```

In the client xterm:

```bash
iperf -c <SERVER_IP> -p <YOUR_TCP_PORT> -t 120 -i 1
```

Replace the placeholders with the values printed by the script and assigned to you. Record the actual output for your report.

Exit the Mininet CLI when finished, then clean up:

```bash
sudo mn -c
```

---

## Task 3 – Cloud-hosted static website and Mininet NAT

**Python file:** `task3/cloud.py`  
**Website file:** `website/index.html`

The supplied Python script creates:

- Three standalone Open vSwitch switches (`s1`, `s2`, `s3`) in a line.
- Two Mininet hosts (`h1` and `h2`).
- A NAT gateway (`nat0`) connected to `s3`.
- The subnet `10.0.0.0/24`.
- `h1` at `10.0.0.1/24`.
- `h2` at `10.0.0.2/24`.
- NAT gateway address `10.0.0.254/24`.
- DNS server `8.8.8.8`.

The script temporarily adjusts `/etc/resolv.conf` only when it detects the `127.0.0.53` resolver configuration, and restores the original configuration when the Mininet network stops.

### 1. Update the website content

Edit `website/index.html`.

Replace:

```text
[YOUR STUDENT ID]
```

with your own student ID. Replace `[DATE]` in the footer with an appropriate update date, if required.

Review the page and make sure its description matches what you actually implement and test.

### 2. Push the website to GitHub

Create a GitHub repository and push this project structure. Keep the `website` directory in the repository.

Example commands, run from the project root:

```bash
git init
git add .
git commit -m "Add 7COM2008 coursework files and static website"
git branch -M main
git remote add origin <YOUR-GITHUB-REPOSITORY-URL>
git push -u origin main
```

If the repository already exists and is connected to this local project, do not repeat `git init` or `git remote add origin`. Check the remote first:

```bash
git remote -v
```

### 3. Deploy the website on Render

In Render:

1. Sign in and connect your GitHub account.
2. Choose **New → Static Site**.
3. Select the repository containing this coursework.
4. Configure the static site as follows:

| Render setting | Value |
|---|---|
| Branch | `main` |
| Root Directory | `website` |
| Build Command | Leave blank |
| Publish Directory | `.` |

5. Create the Static Site and wait for its deployment to finish.
6. Open the generated public `https://...onrender.com` URL and check that the page loads.

Because the HTML file is inside the `website` directory, setting the Render Root Directory to `website` makes that directory the site root. The Publish Directory `.` then points to the directory containing `index.html`.

### 4. Put your actual Render URL in the Python script

Open `task3/cloud.py` and replace:

```python
SITE_URL = "https://YOUR-SITE-NAME.onrender.com"
```

with your real Render URL, including `https://`.

Commit and push this script change if you want the updated coursework code stored on GitHub:

```bash
git add task3/cloud.py
git commit -m "Set deployed Render website URL for Task 3"
git push
```

### 5. Run the Mininet cloud topology

From the repository root:

```bash
sudo mn -c
sudo python3 task3/cloud.py
```

At the Mininet prompt, test the route and gateway:

```text
h1 ip route
h1 ping -c 3 10.0.0.254
```

Test external IP connectivity:

```text
h1 ping -c 3 8.8.8.8
```

Test DNS:

```text
h1 nslookup google.com
```

Open an xterm for `h1`:

```text
xterm h1
```

In the `h1` xterm, test the deployed site:

```bash
curl -I https://YOUR-SITE-NAME.onrender.com
lynx https://YOUR-SITE-NAME.onrender.com
```

Use your actual Render URL. Capture the real output and any errors for troubleshooting and reporting. A successful external ping alone does not prove that the Render website was retrieved; test the actual URL as well.

---

## Git workflow

After making changes, inspect them:

```bash
git status
git diff
```

Stage and commit the relevant files:

```bash
git add task1 task2 task3 website README.md
git commit -m "Update coursework implementation and documentation"
git push
```

Use clear commit messages that describe the change. Do not commit passwords, access tokens, private keys or other credentials.

## Before submission

- [ ] Confirm Task 1 script is complete and matches the official task brief.
- [ ] Replace the Task 2 host, server and TCP port with your allocated values.
- [ ] Confirm ONOS is running and the seven switches connect.
- [ ] Run and record the Task 2 TCP iperf test.
- [ ] Replace the student ID placeholder in `website/index.html`.
- [ ] Deploy the `website` directory as a Render Static Site.
- [ ] Replace the placeholder `SITE_URL` in `task3/cloud.py` with the live Render URL.
- [ ] Test NAT, external connectivity, DNS and retrieval of the actual Render website from Mininet host `h1`.
- [ ] Take screenshots and record actual results required by the coursework brief.
- [ ] Check that the GitHub repository contains the final scripts, website and README.
- [ ] Check the final report against the official submission instructions.

## Notes and limitations

This README is based on the files included in the uploaded repository. It does not replace the official coursework specification, allocation sheet, lab guide or marking rubric. The Task 1 script is empty in the supplied ZIP, and no allocation sheet or report template is included in this repository upload. Confirm those materials before claiming that all task requirements have been completed.
