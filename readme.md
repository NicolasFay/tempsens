# Temperature Tracker and Notifier

This program is built for the Raspberry Pi 4 Model B+ using 64 bit Raspi OS. To operate this software download these files and create a project folder on your RPI. To continue setup from there follow the next steps below.

## Environment Setup

Use a virtual environment and install dependencies by using these commands

* Create the virtual environment: `python3 -m venv .venv`
* Activate it: `source .venv/bin/activate`
* Install dependecies: `pip install -r requirements.txt`

After that create your `.env` folder with values

```text
SMTP_EMAIL = "youremail@smtp.com"
SMTP_PASSWORD = "your smtp password"
RECEIVER_EMAIL = "receiveremail@smtp.com"
TELEGRAM_TOKEN = "numbercode:reallylongtextcode"
TELEGRAM_CHAT_ID = "numbercodehere"
```

## Service File Setup

To run the program on startup and automatically in the background we need to create a service file.

1. Run `sudo nano /etc/systemd/system/tempalert.service` to create your service file
2. Enter this into the file:

```text
[Unit]
Description=TMP102 Low Temperature Alert
After=network-online.target
Wants=network-online.target

[Service]
User=usr
WorkingDirectory=/home/usr/Desktop/tempsens
ExecStart=/home/usr/Desktop/tempsens/.venv/bin/python -u /home/usr/Desktop/tempsens/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target    
```

1. Once you have done that we need systemd to reread the service file. Do `sudo systemctl daemon-reload`
2. Then enable it `sudo systemctl enable tempalert.service`
3. And finally start it up `sudo systemctl start tempalert.service`

Repeat Steps 4-6 if you ever change the service file with `sudo systemctl edit --full tempalert`

---

## Code Breakdown

### config.yaml

### main.py

### config.py

### graph.py

### monitor.py

### notifier.py

### sensor.py

---

## Helpful Commands

### Service Files

#### Lifecycle

* Stop the program: `sudo systemctl stop tempalert`
* Enable the service file: `sudo systemctl enable tempalert`
* Restart the program: `sudo systemctl restart tempalert`
* Start the program: `sudo systemctl start tempalert`
* Read output from the program: `journalctl -u tempalert -f`

#### Other

* List service files`systemctl list-unit-files --type=service`
* Edit service file example: `sudo nano /etc/systemd/system/tempalert.service`
* Tell systemd on rpi to reread all service files: `sudo systemctl daemon-reload`

### RPI Power Save

* Check powersave status: `iw dev wlan0 get power_save`
* Set to on or off: `sudo iw dev wlan0 set power_save on`
* Set it to Wifi connection: `sudo nmcli connection modify "YourWifiName" 802-11-wireless.powersave 0`
* Restart Wifi connection: `sudo nmcli connection up "YourWifiName"`