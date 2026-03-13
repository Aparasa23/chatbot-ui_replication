import React, { useState, useRef, useEffect } from 'react';
import { 
  Plus, 
  Search, 
  ChevronDown, 
  LayoutPanelLeft, 
  Paperclip, 
  ArrowRight,
  User,
  Code,
  Zap
} from 'lucide-react';
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

export default function App() {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState<Message[]>([]);
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Focus input on load
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.focus();
    }
  }, []);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  }, [input]);

  const handleSendMessage = () => {
    if (!input.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');

    // Mock SQL generation
    setTimeout(() => {
      const sqlMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: generateMockSQL(input),
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, sqlMessage]);
    }, 1000);
  };

  const generateMockSQL = (query: string) => {
    const q = query.toLowerCase();
    if (q.includes('user') || q.includes('customer')) {
      return "SELECT id, name, email, created_at\nFROM users\nWHERE status = 'active'\nAND created_at > '2023-01-01'\nORDER BY created_at DESC\nLIMIT 10;";
    } else if (q.includes('order') || q.includes('sale') || q.includes('revenue')) {
      return "SELECT \n  DATE_TRUNC('month', created_at) as month,\n  COUNT(id) as total_orders,\n  SUM(total_amount) as total_revenue\nFROM orders\nGROUP BY 1\nORDER BY 1 DESC;";
    } else if (q.includes('product') || q.includes('inventory')) {
      return "SELECT p.name, c.name as category, p.stock_count\nFROM products p\nJOIN categories c ON p.category_id = c.id\nWHERE p.stock_count < 10\nORDER BY p.stock_count ASC;";
    } else {
      return "-- Generic SQL query response\nSELECT * FROM information_schema.tables \nWHERE table_schema = 'public'\nLIMIT 5;";
    }
  };

  return (
    <div className="flex h-screen bg-[#1a1918] text-[#ececec] font-sans overflow-hidden">
      {/* Sidebar */}
      <aside className={cn(
        "flex flex-col bg-[#131211] border-r border-[#2a2927] transition-all duration-300 h-full",
        isSidebarOpen ? "w-[260px]" : "w-0 overflow-hidden border-none"
      )}>
        {/* Sidebar Header */}
        <div className="p-4 flex flex-col gap-4">
          <div className="flex items-center justify-between">
            <button className="flex items-center gap-2 px-2.5 py-1.5 rounded-lg border border-[#333230] bg-[#1a1918] hover:bg-[#242321] transition-colors text-sm font-medium">
              <div className="bg-white/10 p-1 rounded">
                <div className="border-t-2 border-x-2 border-white/80 w-3 h-3.5"></div>
              </div>
              <span className="font-semibold text-[15px] tracking-tight">Arena</span>
              <ChevronDown className="w-4 h-4 text-[#8a8987]" />
            </button>
            <button 
              onClick={() => setIsSidebarOpen(false)}
              className="p-1.5 text-[#8a8987] hover:text-[#ececec] hover:bg-[#242321] rounded-md"
            >
              <LayoutPanelLeft className="w-4.5 h-4.5" />
            </button>
          </div>

          <div className="space-y-1">
            <button className="flex items-center gap-3 w-full px-3 py-2 text-[#8a8987] hover:text-[#ececec] hover:bg-[#242321] rounded-lg transition-colors text-sm">
              <Plus className="w-4.5 h-4.5" />
              <span>New Chat</span>
            </button>

            <button className="flex items-center gap-3 w-full px-3 py-2 text-[#8a8987] hover:text-[#ececec] hover:bg-[#242321] rounded-lg transition-colors text-sm">
              <Search className="w-4.5 h-4.5" />
              <span>Search</span>
            </button>
          </div>
        </div>

        {/* Sidebar History (Empty as requested) */}
        <div className="flex-1 px-4 pt-6 overflow-y-auto">
          <div className="text-[11px] font-bold text-[#6a6967] uppercase tracking-widest mb-4 px-3">
            Today
          </div>
          <div className="px-3 py-4 text-xs text-[#6a6967] italic font-medium">
            No history yet
          </div>
        </div>

        {/* Sidebar Footer */}
        <div className="p-4 pb-6 mt-auto">
          <div className="flex flex-wrap gap-x-4 gap-y-2 text-[11px] text-[#6a6967] px-2">
            <button className="hover:text-[#8a8987]">Terms of Use</button>
            <button className="hover:text-[#8a8987]">Privacy Policy</button>
            <button className="hover:text-[#8a8987]">Cookies</button>
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 flex flex-col relative overflow-hidden h-full">
        {/* Header */}
        <header className="flex items-center justify-between p-4 h-14">
          <div className="flex items-center">
            {!isSidebarOpen && (
              <button 
                onClick={() => setIsSidebarOpen(true)}
                className="p-1.5 mr-2 text-[#8a8987] hover:text-[#ececec] hover:bg-[#242321] rounded-md"
              >
                <LayoutPanelLeft className="w-4.5 h-4.5" />
              </button>
            )}
            <button className="flex items-center gap-1.5 px-3 py-1 text-[13px] text-[#8a8987] hover:text-[#ececec] hover:bg-[#242321] rounded-md font-semibold transition-colors">
              ⚔️ Battle Mode <ChevronDown className="w-3.5 h-3.5" />
            </button>
          </div>
        </header>

        {/* Chat / Content View */}
        <div className="flex-1 overflow-y-auto flex flex-col">
          {messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full max-w-2xl mx-auto w-full px-4 -mt-12">
              <h1 
                className="text-[40px] md:text-[54px] text-[#ececec] mb-12 text-center leading-tight opacity-90 font-serif"
              >
                What would you like to do?
              </h1>
              
              <div className="w-full max-w-[680px]">
                <ChatInput 
                  value={input} 
                  onChange={setInput} 
                  onSend={handleSendMessage} 
                  textareaRef={textareaRef}
                />
              </div>
            </div>
          ) : (
            <div className="w-full max-w-3xl mx-auto px-4 py-8 space-y-10 pb-40">
              {messages.map((m) => (
                <div key={m.id} className={cn(
                  "flex gap-5",
                  m.role === 'user' ? "flex-row-reverse" : "flex-row"
                )}>
                  <div className={cn(
                    "w-9 h-9 rounded-full flex items-center justify-center flex-shrink-0 mt-1 shadow-sm",
                    m.role === 'assistant' 
                      ? "bg-[#2a2927] border border-[#333230]" 
                      : "bg-emerald-800/80 border border-emerald-700/50"
                  )}>
                    {m.role === 'assistant' ? (
                      <Zap className="w-5 h-5 text-emerald-400 fill-emerald-400" />
                    ) : (
                      <User className="w-5 h-5 text-emerald-100" />
                    )}
                  </div>
                  
                  <div className={cn(
                    "flex-1",
                    m.role === 'user' ? "text-right" : "text-left"
                  )}>
                    <div className={cn(
                      "inline-block rounded-2xl p-4 md:p-5",
                      m.role === 'user' 
                        ? "bg-[#242321] text-[#ececec] border border-[#333230]" 
                        : "bg-transparent text-[#ececec] border border-transparent"
                    )}>
                      {m.role === 'assistant' ? (
                        <div className="space-y-4">
                          <div className="flex items-center gap-2 text-xs text-emerald-400/80 font-bold uppercase tracking-widest">
                            <Code className="w-3.5 h-3.5" />
                            SQL Suggestion
                          </div>
                          <div className="relative group">
                            <pre className="bg-[#131211] p-5 rounded-xl overflow-x-auto text-[#b0ffd9] font-mono text-sm border border-[#2a2927] leading-relaxed shadow-inner">
                              <code>{m.content}</code>
                            </pre>
                            <button 
                              className="absolute top-3 right-3 opacity-0 group-hover:opacity-100 p-2 bg-[#2a2927] rounded-md text-xs text-[#8a8987] hover:text-white transition-all"
                              onClick={() => navigator.clipboard.writeText(m.content)}
                            >
                              Copy
                            </button>
                          </div>
                        </div>
                      ) : (
                        <p className="whitespace-pre-wrap text-[15px] leading-relaxed">{m.content}</p>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Bottom Input (Fixed when messages exist) */}
        {messages.length > 0 && (
          <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-[#1a1918] via-[#1a1918] to-transparent pt-16 pb-8 flex justify-center px-4 pointer-events-none">
            <div className="w-full max-w-[680px] pointer-events-auto">
              <ChatInput 
                value={input} 
                onChange={setInput} 
                onSend={handleSendMessage} 
                textareaRef={textareaRef}
              />
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

function ChatInput({ 
  value, 
  onChange, 
  onSend, 
  textareaRef 
}: { 
  value: string; 
  onChange: (v: string) => void; 
  onSend: () => void;
  textareaRef: React.RefObject<HTMLTextAreaElement | null>;
}) {
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      onSend();
    }
  };

  return (
    <div className="relative bg-[#262524] rounded-[20px] border border-[#333230] shadow-2xl focus-within:border-[#4a4947] focus-within:ring-1 focus-within:ring-[#4a4947]/30 transition-all duration-200">
      <textarea
        ref={textareaRef}
        rows={1}
        placeholder="Ask anything..."
        className="w-full bg-transparent border-none focus:ring-0 text-[#ececec] placeholder-[#7a7977] px-5 py-5 resize-none min-h-[64px] max-h-[300px] text-[16px] leading-relaxed"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={handleKeyDown}
      />
      
      <div className="flex items-center justify-between px-4 pb-4">
        <div className="flex items-center gap-1">
          <button className="flex items-center gap-2 px-3.5 py-2 text-[#8a8987] hover:text-[#ececec] bg-[#333230]/50 hover:bg-[#333230] border border-[#4a4947]/30 rounded-[10px] transition-all text-[13px] font-semibold">
            <Paperclip className="w-4 h-4" />
            <span>Add files</span>
          </button>
        </div>
        
        <div className="flex items-center">
          <button 
            onClick={onSend}
            disabled={!value.trim()}
            className={cn(
              "p-2.5 rounded-xl transition-all shadow-sm flex items-center justify-center",
              value.trim() 
                ? "bg-[#3a3937] text-white hover:bg-[#4a4947] translate-x-0" 
                : "bg-transparent text-[#4a4947] cursor-not-allowed"
            )}
          >
            <ArrowRight className={cn(
              "w-5 h-5 transition-transform",
              value.trim() ? "translate-x-0" : ""
            )} />
          </button>
        </div>
      </div>
    </div>
  );
}
