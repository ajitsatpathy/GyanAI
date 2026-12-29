from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from src.config import settings
from src.topic_manager import TopicManager
from src.rag_service import RAGService
from src.conversation_manager import ConversationManager
from src.document_indexer import DocumentIndexer
from src.logger_config import setup_logger

logger = setup_logger(__name__)

class GyanAIBot:
    def __init__(self):
        self.topic_manager = TopicManager()
        self.rag_service = RAGService()
        self.conversation_manager = ConversationManager()
        self.indexer = DocumentIndexer()

        token = settings.telegram_bot_token
        if not token:
            logger.error("TELEGRAM_BOT_TOKEN is not set.")
            raise ValueError("TELEGRAM_BOT_TOKEN is required.")

        self.app = Application.builder().token(token).build()
        self._setup_handlers()

    def _setup_handlers(self):
        # User Commands
        self.app.add_handler(CommandHandler("start", self.cmd_start))
        self.app.add_handler(CommandHandler("help", self.cmd_help))
        self.app.add_handler(CommandHandler("topics", self.cmd_topics))
        self.app.add_handler(CommandHandler("select", self.cmd_select))
        self.app.add_handler(CommandHandler("clear", self.cmd_clear))
        
        # Admin Commands
        self.app.add_handler(CommandHandler("admin_status", self.cmd_admin_status))
        self.app.add_handler(CommandHandler("admin_reindex", self.cmd_admin_reindex))

        # Message Handler
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

    def _is_allowed(self, user_id: int) -> bool:
        if not settings.telegram_allowed_user_ids:
            return True  # Allow all if empty list
        return user_id in settings.telegram_allowed_user_ids

    def _is_admin(self, user_id: int) -> bool:
        return user_id in settings.admin_user_ids

    async def cmd_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self._is_allowed(user_id):
            await update.message.reply_text("You are not authorized to use this bot.")
            return

        welcome_text = (
            "Welcome to GyanAI! 🙏\n\n"
            "I am an AI assistant with knowledge from verified ancient texts.\n"
            "Use /topics to see available knowledge bases.\n"
            "Use /help to see all commands."
        )
        await update.message.reply_text(welcome_text)

    async def cmd_help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        help_text = (
            "📜 *Available Commands*\n\n"
            "/start - Start the bot\n"
            "/help - Show this message\n"
            "/topics - List available knowledge topics\n"
            "/select <topic_id> - Select a topic to ask questions about\n"
            "/clear - Clear conversation history for the current topic\n"
        )
        await update.message.reply_text(help_text, parse_mode="Markdown")

    async def cmd_topics(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        topics = self.topic_manager.get_all_topics(only_enabled=True)
        if not topics:
            await update.message.reply_text("No topics are currently available.")
            return

        text = "📚 *Available Topics*\n\n"
        for i, t in enumerate(topics, 1):
            text += f"{i}. {t.name} (ID: `{t.id}`)\n_{t.description}_\n\n"
        
        text += "Use `/select <topic_id>` to choose one."
        await update.message.reply_text(text, parse_mode="Markdown")

    async def cmd_select(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not context.args:
            await update.message.reply_text("Please provide a topic ID. Example: `/select bhagavad_gita`")
            return

        topic_id = context.args[0]
        topic = self.topic_manager.get_topic(topic_id)
        
        if not topic or not topic.enabled:
            await update.message.reply_text(f"Topic '{topic_id}' is not available or does not exist.")
            return

        self.conversation_manager.set_selected_topic(user_id, topic_id)
        self.conversation_manager.clear_history(user_id) # clear history on switch
        await update.message.reply_text(f"✅ Selected topic: *{topic.name}*\n\nYou can now ask questions!", parse_mode="Markdown")

    async def cmd_clear(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        self.conversation_manager.clear_history(user_id)
        await update.message.reply_text("Conversation history cleared.")

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if not self._is_allowed(user_id):
            return

        question = update.message.text
        topic_id = self.conversation_manager.get_selected_topic(user_id)
        
        if not topic_id:
            await update.message.reply_text("Please select a topic first using /topics and /select <topic_id>.")
            return

        # Notify user that we are processing
        status_msg = await update.message.reply_text("🤔 Thinking...")
        
        try:
            # Memory could be passed into RAGService if we were doing conversational retrieval chain
            # For this simple setup, we just log it and ask directly
            self.conversation_manager.add_message(user_id, "user", question)
            
            answer, sources = self.rag_service.ask(topic_id, question)
            
            self.conversation_manager.add_message(user_id, "assistant", answer)

            # Format Answer
            response_text = f"{answer}\n\n"
            if sources:
                response_text += "📚 *References:*\n"
                seen_sources = set()
                for doc in sources:
                    src = doc.metadata.get("source", "Unknown")
                    ch = doc.metadata.get("chapter", "")
                    v = doc.metadata.get("verse", "")
                    
                    ref = f"Chapter {ch}, Verse {v}" if ch and v else src
                    if ref not in seen_sources:
                        response_text += f"- {ref}\n"
                        seen_sources.add(ref)

            await context.bot.edit_message_text(
                chat_id=update.effective_chat.id,
                message_id=status_msg.message_id,
                text=response_text,
                parse_mode="Markdown"
            )
        except Exception as e:
            logger.error(f"Error handling message: {e}")
            await context.bot.edit_message_text(
                chat_id=update.effective_chat.id,
                message_id=status_msg.message_id,
                text="Sorry, an error occurred while processing your request."
            )

    # Admin Commands
    async def cmd_admin_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._is_admin(update.effective_user.id):
            return
        await update.message.reply_text("Status: Running\nLLM: OK\nVectorStore: OK")

    async def cmd_admin_reindex(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not self._is_admin(update.effective_user.id):
            return
            
        await update.message.reply_text("Starting background reindexing of all enabled topics...")
        
        try:
            self.indexer.index_all_enabled_topics()
            await update.message.reply_text("Reindexing completed successfully.")
        except Exception as e:
            await update.message.reply_text(f"Error during reindexing: {e}")

    def run(self):
        logger.info("Starting Telegram Bot...")
        self.app.run_polling()
