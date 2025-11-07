"""
Repository para operações com o banco MySQL
"""
import pymysql
from database.connection import get_db_connection
from typing import List, Dict, Optional
import uuid

class ConversationRepository:
    """
    Repository para gerenciar conversas e mensagens
    """

    def __init__(self):
        self.user_id = "default_user"

    def create_conversation(self, user_id: str, title: str = None) -> str:
        """
        Cria uma nova conversa e retorna o conversation_id
        """
        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            conversation_id = str(uuid.uuid4())
            
            cursor.execute(
                "INSERT INTO conversations (conversation_id, user_id, title) VALUES (%s, %s, %s)",
                (conversation_id, user_id, title)
            )
            
            conn.commit()
            return conversation_id
            
        except Exception as e:
            if conn:
                conn.rollback()
            print(f"❌ Erro ao criar conversa: {e}")
            raise e
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def add_message(self, conversation_id: str, role: str, content: str) -> int:
        """
        Adiciona uma mensagem à conversa
        """
        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "INSERT INTO messages (conversation_id, role, content) VALUES (%s, %s, %s)",
                (conversation_id, role, content)
            )
            
            message_id = cursor.lastrowid
            conn.commit()
            return message_id
            
        except Exception as e:
            if conn:
                conn.rollback()
            print(f"❌ Erro ao adicionar mensagem: {e}")
            raise e
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def get_conversation_messages(self, conversation_id: str) -> List[Dict]:
        """
        Recupera todas as mensagens de uma conversa
        """
        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT message_id, conversation_id, role, content, tokens_used, created_at " 
                "FROM messages WHERE conversation_id = %s ORDER BY created_at ASC",
                (conversation_id,)
            )
            
            messages = cursor.fetchall()
            return [
                {
                    "message_id": msg["message_id"],
                    "conversation_id": msg["conversation_id"],
                    "role": msg["role"],
                    "content": msg["content"],
                    "tokens_used": msg["tokens_used"] or 0,
                    "created_at": msg["created_at"]
                }
                for msg in messages
            ]
            
        except Exception as e:
            print(f"❌ Erro ao buscar mensagens: {e}")
            raise e
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def get_user_conversations(self, user_id: str) -> List[Dict]:
        """
        Recupera todas as conversas de um usuário
        """
        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT conversation_id, title, created_at, updated_at "
                "FROM conversations WHERE user_id = %s ORDER BY updated_at DESC",
                (user_id,)
            )
            
            conversations = cursor.fetchall()
            return [
                {
                    "conversation_id": conv["conversation_id"],
                    "title": conv["title"] or "Nova Conversa",
                    "updated_at": conv["updated_at"]
                }
                for conv in conversations
            ]
            
        except Exception as e:
            print(f"❌ Erro ao buscar conversas: {e}")
            raise e
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def delete_conversation(self, conversation_id: str) -> bool:
        """
        Deleta uma conversa e suas mensagens (CASCADE)
        """
        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "DELETE FROM conversations WHERE conversation_id = %s",
                (conversation_id,)
            )
            
            conn.commit()
            return cursor.rowcount > 0
            
        except Exception as e:
            if conn:
                conn.rollback()
            print(f"❌ Erro ao deletar conversa: {e}")
            raise e
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def get_conversation_title(self, conversation_id: str) -> Optional[str]:
        """
        Recupera o título de uma conversa
        """
        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT title FROM conversations WHERE conversation_id = %s",
                (conversation_id,)
            )
            
            result = cursor.fetchone()
            return result["title"] if result else None
            
        except Exception as e:
            print(f"❌ Erro ao buscar título: {e}")
            raise e
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()