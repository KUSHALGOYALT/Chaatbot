import React, { useState } from 'react';

function Chatbot() {
  const [message, setMessage] = useState('');
  const [conversation, setConversation] = useState([]);
  const [loading, setLoading] = useState(false);

  const sendMessage = async (e) => {
    e.preventDefault();
    if (!message.trim()) return;

    const userMessage = message.trim();
    setMessage('');
    
    // Add user message to conversation
    setConversation(prev => [...prev, { type: 'user', text: userMessage }]);
    setLoading(true);

    try {
      const res = await fetch('http://127.0.0.1:8000/api/chat/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: userMessage })
      });
      const data = await res.json();
      const botResponse = res.ok ? data.answer : data.error || 'Error occurred';
      
      // Add bot response to conversation
      setConversation(prev => [...prev, { type: 'bot', text: botResponse }]);
    } catch (err) {
      setConversation(prev => [...prev, { type: 'bot', text: 'Error connecting to backend.' }]);
    }
    setLoading(false);
  };

  return (
    <div style={{ maxWidth: 800, margin: '2rem auto', padding: 20, fontFamily: 'Arial, sans-serif' }}>
      <h1 style={{ textAlign: 'center', color: '#333', marginBottom: 30 }}>
        Hexa Climate AI Assistant
      </h1>
      
      <div style={{ 
        padding: 20, 
        border: '1px solid #ddd', 
        borderRadius: 8, 
        backgroundColor: '#f8f9fa',
        marginBottom: 20 
      }}>
        <p style={{ margin: 0, color: '#666' }}>
          👋 Hi! I'm your Hexa Climate AI assistant. I can help you with information from the uploaded documents. 
          Just ask me anything about the content!
        </p>
      </div>

      {/* Chat Container */}
      <div style={{ 
        border: '1px solid #ddd', 
        borderRadius: 8, 
        height: 400, 
        overflow: 'hidden',
        display: 'flex',
        flexDirection: 'column'
      }}>
        {/* Messages Area */}
        <div style={{ 
          flex: 1, 
          overflowY: 'auto', 
          padding: 20,
          backgroundColor: '#fff'
        }}>
          {conversation.length === 0 && (
            <div style={{ 
              textAlign: 'center', 
              color: '#999', 
              fontStyle: 'italic',
              marginTop: 50
            }}>
              Start a conversation! Ask me about the uploaded content.
            </div>
          )}
          
          {conversation.map((msg, index) => (
            <div key={index} style={{ 
              marginBottom: 15,
              display: 'flex',
              justifyContent: msg.type === 'user' ? 'flex-end' : 'flex-start'
            }}>
              <div style={{
                maxWidth: '70%',
                padding: '10px 15px',
                borderRadius: msg.type === 'user' ? '20px 20px 5px 20px' : '20px 20px 20px 5px',
                backgroundColor: msg.type === 'user' ? '#007bff' : '#e9ecef',
                color: msg.type === 'user' ? 'white' : '#333',
                wordWrap: 'break-word',
                lineHeight: 1.4
              }}>
                <strong style={{ fontSize: '12px', opacity: 0.8 }}>
                  {msg.type === 'user' ? 'You' : 'AI Assistant'}
                </strong>
                <div style={{ marginTop: 5, whiteSpace: 'pre-wrap' }}>
                  {msg.text}
                </div>
              </div>
            </div>
          ))}
          
          {loading && (
            <div style={{ display: 'flex', justifyContent: 'flex-start', marginBottom: 15 }}>
              <div style={{
                maxWidth: '70%',
                padding: '10px 15px',
                borderRadius: '20px 20px 20px 5px',
                backgroundColor: '#e9ecef',
                color: '#333'
              }}>
                <strong style={{ fontSize: '12px', opacity: 0.8 }}>AI Assistant</strong>
                <div style={{ marginTop: 5 }}>
                  <span style={{ opacity: 0.6 }}>Thinking... 💭</span>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Input Area */}
        <div style={{ 
          padding: 20, 
          borderTop: '1px solid #ddd',
          backgroundColor: '#f8f9fa'
        }}>
          <form onSubmit={sendMessage} style={{ display: 'flex', gap: 10 }}>
            <input
              type="text"
              value={message}
              onChange={e => setMessage(e.target.value)}
              placeholder="Type your message here..."
              style={{ 
                flex: 1,
                padding: 12, 
                border: '1px solid #ddd',
                borderRadius: 25,
                fontSize: 14,
                outline: 'none'
              }}
              disabled={loading}
            />
            <button 
              type="submit" 
              disabled={loading || !message.trim()}
              style={{ 
                padding: '12px 20px', 
                backgroundColor: loading ? '#6c757d' : '#28a745', 
                color: 'white', 
                border: 'none', 
                borderRadius: 25,
                fontSize: 14,
                cursor: loading ? 'not-allowed' : 'pointer',
                minWidth: 80
              }}
            >
              {loading ? '...' : 'Send'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}

export default Chatbot;
