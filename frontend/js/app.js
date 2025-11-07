// ==================== Config ====================
const API_BASE_URL = 'http://localhost:5000/api/chat';

// Estado global
let currentConversationId = null;
let isLoading = false;

// ==================== DOM ====================
const sidebar = document.getElementById('sidebar');
const conversationList = document.getElementById('conversationList');
const messagesContainer = document.getElementById('messagesContainer');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const newChatBtn = document.getElementById('newChatBtn');
const sidebarToggleBtn = document.getElementById('sidebarToggleBtn');
const chatTitle = document.getElementById('chatTitle');
const loadingOverlay = document.getElementById('loadingOverlay');

// Modal/Exclusão
const confirmDeleteModal = document.getElementById('confirmDeleteModal');
const confirmDeleteBtn = document.getElementById('confirmDeleteBtn');
const cancelDeleteBtn = document.getElementById('cancelDeleteBtn');
let lastFocusedBeforeModal = null;
let deleteTargetId = null;

// ==================== Init ====================
document.addEventListener('DOMContentLoaded', async () => {
  console.log('🚀 Inicializando aplicação...');
  console.log('📡 Backend URL:', API_BASE_URL);
  setAriaExpanded();
  await loadConversations();
  setupEventListeners();
});

// ==================== A11y helper ====================
function setAriaExpanded() {
  const isMobile = window.matchMedia('(max-width: 480px)').matches;
  const expanded = isMobile ? sidebar.classList.contains('open') : !sidebar.classList.contains('mini');
  sidebarToggleBtn.setAttribute('aria-expanded', String(expanded));
}

// ==================== Events ====================
function setupEventListeners() {
  sendBtn.addEventListener('click', sendMessage);
  newChatBtn.addEventListener('click', startNewChat);

  sidebarToggleBtn.addEventListener('click', () => {
    const isMobile = window.matchMedia('(max-width: 480px)').matches;
    if (isMobile) sidebar.classList.toggle('open'); else sidebar.classList.toggle('mini');
    setAriaExpanded();
  });

  document.addEventListener('keydown', (e) => {
    if (!confirmDeleteModal.hidden) return;
    if (e.key !== 'Escape') return;
    const isMobile = window.matchMedia('(max-width: 480px)').matches;
    if (isMobile && sidebar.classList.contains('open')) {
      sidebar.classList.remove('open'); setAriaExpanded(); sidebarToggleBtn.focus();
    } else if (!isMobile && !sidebar.classList.contains('mini')) {
      sidebar.classList.add('mini'); setAriaExpanded(); sidebarToggleBtn.focus();
    }
  });

  document.querySelector('.chat-panel').addEventListener('click', () => {
    const isMobile = window.matchMedia('(max-width: 480px)').matches;
    if (isMobile && sidebar.classList.contains('open')) {
      sidebar.classList.remove('open'); setAriaExpanded();
    }
  });

  messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); }
  });
  messageInput.addEventListener('input', () => {
    messageInput.style.height = 'auto';
    messageInput.style.height = messageInput.scrollHeight + 'px';
  });
  messageInput.focus();

  cancelDeleteBtn.addEventListener('click', closeConfirmDelete);
  document.addEventListener('keydown', (e) => {
    if (confirmDeleteModal.hidden) return;
    if (e.key === 'Escape') closeConfirmDelete();
  });
  confirmDeleteModal.addEventListener('click', (e) => {
    if (e.target === confirmDeleteModal) closeConfirmDelete();
  });
  confirmDeleteBtn.addEventListener('click', confirmDeleteConversation);
}

// ===== Exclusão =====
function openConfirmDeleteFor(id, triggerEl){
  deleteTargetId = id;
  lastFocusedBeforeModal = triggerEl || document.activeElement;
  confirmDeleteModal.hidden = false;
  confirmDeleteBtn.focus();
  document.body.style.overflow = 'hidden';
}
function closeConfirmDelete(){
  confirmDeleteModal.hidden = true;
  document.body.style.overflow = '';
  deleteTargetId = null;
  if (lastFocusedBeforeModal) lastFocusedBeforeModal.focus();
}
async function confirmDeleteConversation(){
  try{
    const resp = await fetch(`${API_BASE_URL}/${deleteTargetId}`, { method: 'DELETE' });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    closeConfirmDelete();

    if (currentConversationId === deleteTargetId){
      currentConversationId = null;
      if (chatTitle) chatTitle.textContent = ' Chatbot IA';
      messagesContainer.innerHTML = `
        <div class="welcome-message">
          <h2>Olá! </h2>
          <p>Sou seu assistente de IA usando </p>
          <p class="info">Como posso ajudar você hoje?</p>
        </div>`;
    }
    await loadConversations();
  }catch(err){
    console.error('❌ Erro ao apagar:', err);
    alert('Não foi possível apagar a conversa. Tente novamente.');
  }
}

// ==================== Conversas ====================
async function loadConversations() {
  try {
    console.log('📥 Carregando conversas...');
    const response = await fetch(API_BASE_URL);
    
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`);
    }
    
    const conversations = await response.json();
    console.log('✅ Conversas carregadas:', conversations.length);

    conversationList.innerHTML = '';
    if (!conversations.length) {
      conversationList.innerHTML = `
        <p style="padding: 20px; text-align: center; opacity: .7; font-size: 14px;">
          Nenhuma conversa ainda.<br/>Clique em "Nova Conversa" para começar!
        </p>`;
      return;
    }
    conversations.forEach(conv => conversationList.appendChild(createConversationItem(conv)));
  } catch (err) {
    console.error('❌ Erro ao carregar conversas:', err);
    conversationList.innerHTML = `
      <p style="padding: 20px; color: #dc3545; font-size: 14px;">
        ⚠️ Erro ao carregar conversas.<br/>
        ${err.message}<br/>
        Verifique se o backend está rodando em ${API_BASE_URL}
      </p>`;
  }
}

function createConversationItem(conv) {
  const item = document.createElement('div');
  item.className = 'conversation-item';
  if (conv.conversation_id === currentConversationId) item.classList.add('active');

  item.innerHTML = `
    <h4>${conv.title || 'Nova Conversa'}</h4>
    <span>${formatDate(conv.updated_at)}</span>
    <button class="btn-delete" aria-label="Apagar conversa" title="Apagar">
      <svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none">
        <path d="M3 6h18M9 6V4a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2m-8 0h8m-1 14a2 2 0 0 1-2 2H10a2 2 0 0 1-2-2V6h10v14z"
              stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    </button>
  `;

  item.addEventListener('click', (e) => {
    if (e.target.closest && e.target.closest('.btn-delete')) return;
    loadConversation(conv.conversation_id);
  });

  const delBtn = item.querySelector('.btn-delete');
  delBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    openConfirmDeleteFor(conv.conversation_id, delBtn);
  });

  return item;
}

async function loadConversation(conversationId) {
  try {
    console.log('📖 Carregando conversa:', conversationId);
    showLoading(true);
    
    const response = await fetch(`${API_BASE_URL}/${conversationId}`);
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`);
    }
    
    const messages = await response.json();
    console.log('✅ Mensagens carregadas:', messages.length);
    
    currentConversationId = conversationId;
    messagesContainer.innerHTML = '';
    messages.forEach(msg => appendMessage(msg.role, msg.content, false));
    await loadConversations();
    scrollToBottom();
    messageInput.focus();
  } catch (err) {
    console.error('❌ Erro ao carregar conversa:', err);
    alert(`Erro ao carregar conversa:\n${err.message}`);
  } finally {
    showLoading(false);
  }
}

// ==================== Chat ====================
async function sendMessage() {
  const message = messageInput.value.trim();
  if (!message || isLoading) return;
  
  console.log('📤 Enviando mensagem:', message);
  setInputState(false); 
  isLoading = true;

  try {
    if (currentConversationId) {
      await continueConversation(message);
    } else {
      await startConversation(message);
    }
  } catch (err) {
    console.error('❌ Erro ao enviar mensagem:', err);
    
    let errorMsg = '❌ Desculpe, ocorreu um erro ao processar sua mensagem.\n\n';
    
    // Identifica o tipo de erro
    if (err.message.includes('Failed to fetch') || err.name === 'TypeError') {
      errorMsg += '🔌 Não foi possível conectar ao backend.\n';
      errorMsg += `Verifique se está rodando em ${API_BASE_URL}`;
    } else if (err.message.includes('CORS')) {
      errorMsg += '🚫 Erro de CORS. Configure flask-cors no backend:\n';
      errorMsg += 'pip install flask-cors\n';
      errorMsg += 'CORS(app)';
    } else if (err.message.includes('HTTP')) {
      errorMsg += `⚠️ Erro do servidor: ${err.message}`;
    } else {
      errorMsg += err.message;
    }
    
    appendMessage('assistant', errorMsg, true);
  } finally {
    setInputState(true); 
    isLoading = false; 
    messageInput.focus();
  }
}

async function continueConversation(message) {
  appendMessage('user', message, true);
  messageInput.value = ''; 
  messageInput.style.height = 'auto'; 
  scrollToBottom(); 
  showLoading(true);

  console.log('🔄 Continuando conversa:', currentConversationId);
  
  const response = await fetch(`${API_BASE_URL}/${currentConversationId}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'application/json'
    },
    body: JSON.stringify({ message: message })
  });
  
  console.log('📡 Status da resposta:', response.status);
  
  if (!response.ok) {
    const errorText = await response.text();
    console.error('❌ Resposta do backend:', errorText);
    throw new Error(`HTTP ${response.status}: ${errorText}`);
  }
  
  const data = await response.json();
  console.log('✅ Resposta recebida:', data);

  showLoading(false);
  appendMessage('assistant', data.response, true);
  scrollToBottom();
}

async function startConversation(message) {
  appendMessage('user', message, true);
  messageInput.value = ''; 
  messageInput.style.height = 'auto'; 
  scrollToBottom(); 
  showLoading(true);

  console.log('🆕 Iniciando nova conversa...');
  
  const response = await fetch(`${API_BASE_URL}/start`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'application/json'
    },
    body: JSON.stringify({ message: message })
  });
  
  console.log('📡 Status da resposta:', response.status);
  
  if (!response.ok) {
    const errorText = await response.text();
    console.error('❌ Resposta do backend:', errorText);
    throw new Error(`HTTP ${response.status}: ${errorText}`);
  }
  
  const data = await response.json();
  console.log('✅ Resposta recebida:', data);

  currentConversationId = data.conversation_id;
  if (chatTitle) chatTitle.textContent = ` ${data.title}`;

  showLoading(false);
  appendMessage('assistant', data.response, true);
  await loadConversations();
  scrollToBottom();
}

function startNewChat() {
  console.log('➕ Nova conversa iniciada');
  currentConversationId = null;
  messagesContainer.innerHTML = `
    <div class="welcome-message">
      <h2>Olá! </h2>
      <p>Sou seu assistente de IA usando <strong></strong></p>
      <p class="info">Como posso ajudar você hoje?</p>
    </div>`;
  messageInput.value = ''; 
  messageInput.style.height = 'auto'; 
  messageInput.focus();
  document.querySelectorAll('.conversation-item').forEach(i => i.classList.remove('active'));
}

// ==================== Render helpers ====================
function appendMessage(role, content, animate = true) {
  const messageDiv = document.createElement('div');
  messageDiv.className = `message ${role}`;
  if (animate) messageDiv.style.opacity = '0';

  const contentDiv = document.createElement('div');
  contentDiv.className = 'message-content';

  let formattedContent = content;
  if (content.includes('\n\n')) {
    const paragraphs = content.split('\n\n').filter(p => p.trim() !== '');
    formattedContent = paragraphs.map(p => `<p>${escapeHtml(p.trim()).replace(/\n/g, '<br>')}</p>`).join('');
  } else if (content.includes('\n')) {
    formattedContent = `<p>${escapeHtml(content).replace(/\n/g, '<br>')}</p>`;
  } else {
    formattedContent = `<p>${escapeHtml(content)}</p>`;
  }
  formattedContent = processMarkdown(formattedContent);
  contentDiv.innerHTML = formattedContent;

  messageDiv.appendChild(contentDiv);
  const welcomeMsg = messagesContainer.querySelector('.welcome-message');
  if (welcomeMsg) welcomeMsg.remove();
  messagesContainer.appendChild(messageDiv);

  if (animate) {
    setTimeout(() => { 
      messageDiv.style.transition = 'opacity .3s ease'; 
      messageDiv.style.opacity = '1'; 
    }, 10);
  }
}

function escapeHtml(text) {
  const div = document.createElement('div'); 
  div.textContent = text; 
  return div.innerHTML;
}

function processMarkdown(html) {
  html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
  html = html.replace(/__(.*?)__/g, '<strong>$1</strong>');
  html = html.replace(/\*(.*?)\*/g, '<em>$1</em>');
  html = html.replace(/_(.*?)_/g, '<em>$1</em>');
  html = html.replace(/`([^`]+)`/g, '<code>$1</code>');
  html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank">$1</a>');
  return html;
}

// ==================== Utils ====================
function scrollToBottom() { 
  setTimeout(() => { 
    messagesContainer.scrollTop = messagesContainer.scrollHeight; 
  }, 100); 
}

function setInputState(enabled) {
  messageInput.disabled = !enabled; 
  sendBtn.disabled = !enabled;
  const btnText = sendBtn.querySelector('.btn-text') || sendBtn.querySelector('span');
  if (btnText) btnText.textContent = enabled ? 'Enviar' : 'Enviando...';
}

function showLoading(show) { 
  if (loadingOverlay) loadingOverlay.style.display = show ? 'flex' : 'none'; 
}

function formatDate(dateString) {
  const date = new Date(dateString); 
  const now = new Date(); 
  const diffMs = now - date; 
  const diffMins = Math.floor(diffMs / 60000);
  
  if (diffMins < 1) return 'Agora';
  if (diffMins < 60) return `${diffMins} min atrás`;
  if (diffMins < 1440) return `${Math.floor(diffMins / 60)}h atrás`;
  if (diffMins < 10080) return `${Math.floor(diffMins / 1440)} dia(s) atrás`;
  return date.toLocaleDateString('pt-BR', { 
    day: '2-digit', 
    month: 'short', 
    hour: '2-digit', 
    minute: '2-digit' 
  });
}



