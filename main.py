import time
import logging
from collections import deque
#from gpiozero import LED

from config import load_settings

from components.monitor import AlertState
from components.notifier import EmailNotifier
from components.sensor import TMP102
from components.graph import make_graph_png
from components.telegram_bot import TelegramBot

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(name)s: %(message)s",
)
logging.getLogger("httpx").setLevel(logging.WARNING) # hides telegram token

def main():
    logger = logging.getLogger(__name__) 
    s = load_settings()
    #led = LED(17)
    sensor = TMP102()
    state = AlertState(s.temp_threshold_f, s.alert_cooldown, s.required_readings)
    notifier = EmailNotifier(s.smtp_email, s.smtp_password,
                             s.receiver_email, s.temp_threshold_f)
    records = deque(maxlen=s.records_kept)

    def get_graph(records):
        try:
            rec = list(records)
            if rec < 2:
                return None
            return make_graph_png(rec, s.temp_threshold_f, s.check_interval)
        except Exception as e:
            logger.error("Error converting records to list")
    
    bot = TelegramBot(
        s.telegram_token,
        s.telegram_chat_id,
        get_latest_temp=lambda: records[-1] if records else None,
        get_graph=get_graph(records),
        state=state
    )
    bot.start()

    loop_count = 0
    temp = None
    while True:
        try:
            temp = sensor.read_f()
            records.append(temp)
            logger.info("Current Temp: %.2f°F", temp)

            should_alert = state.update(temp, time.time())
            #led.value = state.below_thresh

            if not bot.thread.is_alive():
                logger.error("Telegram thread died, restarting")
                bot.start()
            
            if should_alert:
                try:
                    graph = make_graph_png(list(records), s.temp_threshold_f,
                                            s.check_interval)
                except Exception as e:
                    logger.error("Graph Error: %s", e)
                    graph = None

                if notifier.send_low_temp(temp, graph, s.image_path):
                    state.mark_sent(time.time())
        except Exception as e:
            logger.error("Loop Error: %s", e)

        # heart beat for the program logs
        loop_count += 1
        if loop_count % 10 == 0:
            logger.info("alive: temp=%.1f records=%d", temp, len(records))
        
        time.sleep(s.check_interval)

if __name__ == "__main__":
    main()