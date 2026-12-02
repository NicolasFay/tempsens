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

```text
main.py
config.py
config.yaml
components/
├── sensor.py
├── monitor.py
├── graph.py
├── notifier.py
└── telegram_bot.py
```

### `main.py`

The entry point. It builds each component, starts the Telegram bot, then runs the main loop:
read the sensor, store the reading, update the alert state, set the LED, and send an email if
an alert is due. It's the only file that knows about everything else, and the components receive
their settings as arguments rather than importing config themselves. Graph and email failures
are caught inside the loop, so one bad send never stops monitoring.

### `config.py`

Loads `.env` (secrets) and `config.yaml` (tunable settings) into a single frozen `Settings` dataclass
Missing secrets stop the program at startup with a clear message instead of failing hours later.
Missing or partial config values fall back to defaults. All paths are anchored to the file's own
location (`BASE_DIR`), so it works the same under systemd as it does from a terminal. The Telegram
token is excluded from the dataclass repr so it can't leak into logs.

### `components/sensor.py`

A small `TMP102` driver class. It reads two bytes over I2C, extracts the 12-bit two's-complement
value, scales it by 0.0625 °C per step, and converts to °F. Keeping the sensor behind a class
with a single `read_f()` method means a fake sensor can replace it for testing without a Pi.

### `components/monitor.py`

The alert logic, with no hardware, network, or sleeping. `AlertState.update()` takes a temperature
and a timestamp and returns `True` when an alert should be sent: after three consecutive low
readings, outside the cooldown window. It also exposes `below_thresh` for the LED. Because the
time is passed in rather than read inside, the logic can be unit tested with made-up timestamps.

### `components/graph.py`

Draws the recent-readings chart with a threshold line and returns it as PNG bytes in memory,
with no temp files. It uses matplotlib's `Figure` directly instead of `pyplot`, which avoids
needing a display and avoids the memory growth that `pyplot` causes in a long-running loop.

### `components/notifier.py`

`EmailNotifier` builds a multipart email with a plain-text fallback and an HTML body. The graph
and a static image are embedded inline using `cid:` references rather than attached. It sends
over Gmail SMTP with an app password and returns `True` or `False`, so the caller only marks an
alert as sent when delivery actually succeeded.

### `components/telegram_bot.py`

Lets you query the Pi from your phone (`/temp` returns the latest reading). The bot's async
polling runs in a background daemon thread with its own event loop, so it doesn't block the sensor
loop. Messages from any chat other than your configured chat ID are ignored. The bot gets the
latest reading through a callback, so it doesn't depend on the sensor or the loop.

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
