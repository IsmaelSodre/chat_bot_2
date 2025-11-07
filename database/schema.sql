-- ========================================
-- CHATBOT AGENT SYSTEM - MySQL Schema
-- Microsoft Agent Framework + Gemini API
-- ========================================

-- ========================================
-- PASSO 1: Criar o Database
-- ========================================
CREATE DATABASE IF NOT EXISTS chatbot_db 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- Usar o database
USE chatbot_db;


-- ========================================
-- PASSO 2: Deletar tabelas se existirem
-- (Para recriar do zero)
-- ========================================
DROP TABLE IF EXISTS messages;
DROP TABLE IF EXISTS conversations;


-- ========================================
-- PASSO 3: Criar tabela CONVERSATIONS
-- Armazena metadados das conversas
-- ========================================
CREATE TABLE conversations (
    -- ID único da conversa (UUID formato string)
    conversation_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    
    -- ID do usuário (para multi-usuário no futuro)
    user_id VARCHAR(256) NOT NULL,
    
    -- Título da conversa (gerado automaticamente pelo TitleGeneratorAgent)
    title VARCHAR(256) DEFAULT NULL,
    
    -- Timestamps automáticos
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- Índice para buscar conversas por usuário (ordenado por mais recente)
    INDEX idx_conversations_user_id (user_id, updated_at DESC)
    
) ENGINE=InnoDB 
DEFAULT CHARSET=utf8mb4 
COLLATE=utf8mb4_unicode_ci
COMMENT='Armazena metadados das conversas do chatbot';


-- ========================================
-- PASSO 4: Criar tabela MESSAGES
-- Armazena todas as mensagens (Thread do Agent Framework)
-- ========================================
CREATE TABLE messages (
    -- ID único da mensagem (auto-incremento)
    message_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    
    -- Referência à conversa (chave estrangeira)
    conversation_id CHAR(36) NOT NULL,
    
    -- Papel/role: 'user' ou 'assistant'
    role ENUM('user', 'assistant') NOT NULL,
    
    -- Conteúdo da mensagem
    content TEXT NOT NULL,
    
    -- Tokens usados (para controle de custos)
    tokens_used INT DEFAULT 0,
    
    -- Timestamp de criação
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Índice para buscar mensagens de uma conversa (ordenado cronologicamente)
    INDEX idx_messages_conversation (conversation_id, created_at ASC),
    
    -- Chave estrangeira com CASCADE DELETE
    -- Se uma conversa for deletada, todas suas mensagens são deletadas automaticamente
    FOREIGN KEY (conversation_id) 
        REFERENCES conversations(conversation_id) 
        ON DELETE CASCADE
        
) ENGINE=InnoDB 
DEFAULT CHARSET=utf8mb4 
COLLATE=utf8mb4_unicode_ci
COMMENT='Armazena todas as mensagens do chatbot (Thread do Agent Framework)';


-- ========================================
-- PASSO 5: Criar TRIGGER para atualizar timestamp
-- Quando uma nova mensagem é inserida, atualiza o updated_at da conversa
-- ========================================
DELIMITER $$

DROP TRIGGER IF EXISTS trigger_update_conversation$$

CREATE TRIGGER trigger_update_conversation
AFTER INSERT ON messages
FOR EACH ROW
BEGIN
    -- Atualiza o timestamp da conversa quando nova mensagem é adicionada
    UPDATE conversations 
    SET updated_at = NOW() 
    WHERE conversation_id = NEW.conversation_id;
END$$

DELIMITER ;


-- ========================================
-- PASSO 6: Verificar se tudo foi criado
-- ========================================

-- Listar todas as tabelas
SHOW TABLES;

-- Ver estrutura da tabela conversations
DESCRIBE conversations;

-- Ver estrutura da tabela messages
DESCRIBE messages;

-- Ver triggers criados
SHOW TRIGGERS;


-- ========================================
-- PASSO 7: Inserir dados de teste (OPCIONAL)
-- Descomente para testar o schema
-- ========================================

/*
-- Inserir conversa de teste
INSERT INTO conversations (conversation_id, user_id, title) 
VALUES 
    ('550e8400-e29b-41d4-a716-446655440000', 'default_user', 'Teste de Conversa');

-- Inserir mensagens de teste
INSERT INTO messages (conversation_id, role, content) 
VALUES 
    ('550e8400-e29b-41d4-a716-446655440000', 'user', 'Olá! Como você funciona?'),
    ('550e8400-e29b-41d4-a716-446655440000', 'assistant', 'Olá! Sou um chatbot usando Microsoft Agent Framework.');

-- Verificar dados inseridos
SELECT * FROM conversations;
SELECT * FROM messages;
*/


-- ========================================
-- SCRIPT CONCLUÍDO!
-- ========================================
-- Database: chatbot_db
-- Tabelas: conversations, messages
-- Triggers: trigger_update_conversation
-- Status: ✅ Pronto para uso!
-- ========================================
