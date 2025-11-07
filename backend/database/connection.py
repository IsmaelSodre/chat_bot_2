# database/connection.py
"""
Módulo de conexão com MySQL
Gerencia conexão com o banco de dados usando PyMySQL
"""
import pymysql
from pymysql.cursors import DictCursor
import os
from dotenv import load_dotenv
from urllib.parse import urlparse

# Carregar variáveis de ambiente
load_dotenv()

def get_db_connection():
    """
    Cria e retorna uma conexão com MySQL
    """
    try:
        database_url = os.getenv("DATABASE_URL")
        if not database_url:
            raise ValueError("DATABASE_URL não configurada no arquivo .env")

        parsed = urlparse(database_url)

        host = parsed.hostname or 'localhost'
        port = parsed.port or 3306
        user = parsed.username or 'root'
        password = parsed.password or ''
        database = parsed.path.lstrip('/') or 'chatbot_db'

        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset='utf8mb4',
            cursorclass=DictCursor,
            autocommit=False
        )
        return conn

    except pymysql.Error as e:
        print(f" Erro ao conectar ao MySQL: {e}")
        raise
    except Exception as e:
        print(f" Erro ao processar DATABASE_URL: {e}")
        raise

def init_database():
    """
    Inicializa database: conversations, messages, trigger.
    """
    conn = None
    cursor = None
    try:
        print(" Inicializando banco de dados MySQL...")
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                conversation_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
                user_id VARCHAR(256) NOT NULL,
                title VARCHAR(256) DEFAULT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_conversations_user_id (user_id, updated_at DESC)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                message_id BIGINT AUTO_INCREMENT PRIMARY KEY,
                conversation_id CHAR(36) NOT NULL,
                role ENUM('user', 'assistant') NOT NULL,
                content TEXT NOT NULL,
                tokens_used INT DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_messages_conversation (conversation_id, created_at ASC),
                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(conversation_id)
                    ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

        cursor.execute("DROP TRIGGER IF EXISTS trigger_update_conversation")
        cursor.execute("""
            CREATE TRIGGER trigger_update_conversation
            AFTER INSERT ON messages
            FOR EACH ROW
            BEGIN
                UPDATE conversations
                SET updated_at = NOW()
                WHERE conversation_id = NEW.conversation_id;
            END
        """)

        conn.commit()
        print("   Database MySQL inicializado com sucesso!")
    except Exception as e:
        if conn:
            conn.rollback()
        print(f" Erro ao inicializar database: {e}")
        raise
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
