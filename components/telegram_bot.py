import asyncio
import logging
import threading

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

logger = logging.getLogger(__name__)


class TelegramBot:
    def __init__(self, token, chat_id, get_latest_temp, get_graph, state):
        self.chat_id = chat_id
        self.get_latest_temp = get_latest_temp  # callable returning float or None
        self.get_graph = get_graph  # callable returning img or None
        self.state = state
        self.app = Application.builder().token(token).build()
        self.app.add_handler(CommandHandler("start", self._temp))
        self.app.add_handler(CommandHandler("help", self._help))
        self.app.add_handler(CommandHandler("temp", self._temp))
        self.app.add_handler(CommandHandler("graph", self._graph))
        self.app.add_handler(CommandHandler("notifoff", self._notif_disable))
        self.app.add_handler(CommandHandler("notifon", self._notif_enable))

    def _authorized(self, update: Update) -> bool:
        return update.effective_chat.id == self.chat_id

    async def _help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """list available commands"""
        if not self._authorized(update):
            logger.warning("Ignored message from chat %s", update.effective_chat.id)
            return
        text = (
            "/temp      - check current temp"
            "/graph     - get graph of recent readings"
            "/notifon   - turn on email notifications"
            "/notifoff  - turn off email notifications"
        )
        await update.message.reply_text(text)
        
    async def _temp(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """get the most recent temperature reading and send a reply message"""
        if not self._authorized(update):
            logger.warning("Ignored message from chat %s", update.effective_chat.id)
            return
        temp = self.get_latest_temp()
        text = "No reading yet." if temp is None else f"Current temp: {temp:.1f}°F"
        await update.message.reply_text(text)

    async def _graph(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """get the most recent temperature reading and send a reply message"""
        if not self._authorized(update):
            logger.warning("Ignored message from chat %s", update.effective_chat.id)
            return
        
        await update.message.reply_text(text)

    async def _notif_disable(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """turn OFF email notifications"""
        if not self._authorized(update):
            logger.warning("Ignored message from chat %s", update.effective_chat.id)
            return
        text = "Email Notifications Disabled" if self.state.disable() else "Notifications are already off"
        await update.message.reply_text(text)

    async def _notif_enable(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """turn ON email notifications"""
        if not self._authorized(update):
            logger.warning("Ignored message from chat %s", update.effective_chat.id)
            return
        text = "Email Notifications Enabled" if self.state.enable() else "Notifications are already on"
        await update.message.reply_text(text)

    def start(self):
        """Run the bot in a background thread so the main loop keeps going."""
        def run():
            asyncio.set_event_loop(asyncio.new_event_loop())
            self.app.run_polling(stop_signals=None)  # signals only work in the main thread

        # keeps a reference of itself so we can check if its alive
        self.thread = threading.Thread(target=run, daemon=True, name="telegram")
        self.thread.start()
        logger.info("Telegram bot started")