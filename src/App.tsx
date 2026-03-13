import React, { useState } from 'react';
import { 
  Plus, 
  Trophy, 
  Search, 
  PanelLeft, 
  ChevronDown, 
  Paperclip, 
  Globe, 
  Image as ImageIcon, 
  Code, 
  Play, 
  Monitor, 
  ArrowRight,
  Zap,
  Swords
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
  sql?: string;
}

const App: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);

  const handleSend = () => {
    if (!input.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');

    // Mock response for Text2SQL
    setTimeout(() => {
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: "Here is the SQL query for your request:",
        sql: `SELECT name, sales \nFROM users \nWHERE region = 'North America' \nORDER BY sales DESC \nLIMIT 10;`
      };
      setMessages((prev) => [...prev, assistantMessage]);
    }, 1000);
  };

  return (
    <div className="flex h-screen w-full bg-[#1c1c1b] text-[#e5e5e5] font-inter overflow-hidden">
      {/* Sidebar */}
      <aside className={cn(
        "bg-[#161616] border-r border-[#252525] flex flex-col transition-all duration-300 overflow-hidden",
        isSidebarOpen ? "w-[260px]" : "w-0"
      )}>
        <div className="p-4 flex items-center justify-between border-b border-[#2a2a2a]">
          <div className="flex items-center gap-2 px-1 py-1 cursor-pointer hover:bg-white/5 rounded-lg border border-transparent hover:border-[#333] transition-all">
            <div className="flex items-center gap-2 bg-[#2a2a2a] px-3 py-1.5 rounded-lg border border-[#3a3a39]">
              <span className="text-xl font-serif italic flex items-center gap-1.5">
                <span className="scale-y-125 mb-1 text-2xl font-normal">🏛️</span>
                Arena
              </span>
              <ChevronDown size={14} className="text-gray-500 mt-1" />
            </div>
          </div>
          <button onClick={() => setIsSidebarOpen(false)} className="text-gray-500 hover:text-white transition-colors">
            <PanelLeft size={22} strokeWidth={1.5} />
          </button>
        </div>

        <div className="p-3 space-y-1.5 flex-1 overflow-y-auto custom-scrollbar">
          <button className="w-full flex items-center gap-3 px-3 py-2.5 text-[15px] font-medium text-[#ccc] hover:text-[#eee] hover:bg-white/5 rounded-[10px] transition-colors group">
            <Plus size={20} className="text-[#666] group-hover:text-[#aaa]" strokeWidth={1.5} />
            <span>New Chat</span>
          </button>
          <button className="w-full flex items-center gap-3 px-3 py-2.5 text-[15px] font-medium text-[#ccc] hover:text-[#eee] hover:bg-white/5 rounded-[10px] transition-colors group">
            <Trophy size={20} className="text-[#666] group-hover:text-[#aaa]" strokeWidth={1.5} />
            <span>Leaderboard</span>
          </button>
          <button className="w-full flex items-center gap-3 px-3 py-2.5 text-[15px] font-medium text-[#ccc] hover:text-[#eee] hover:bg-white/5 rounded-[10px] transition-colors group">
            <Search size={20} className="text-[#666] group-hover:text-[#aaa]" strokeWidth={1.5} />
            <span>Search</span>
          </button>

          <div className="mt-8">
            <div className="px-3 py-2 text-[11px] font-bold text-[#555] uppercase tracking-wider">Today</div>
            <div className="space-y-1">
              {['I am working on creatin...', 'Behave like an expert in...'].map((chat, i) => (
                <div key={i} className="group flex items-center gap-3 px-3 py-2.5 text-sm hover:bg-white/5 rounded-[10px] cursor-pointer group transition-colors">
                  <Zap size={16} className="text-[#666] group-hover:text-amber-500/80 transition-colors" />
                  <span className="truncate flex-1 text-[#aaa] group-hover:text-[#eee] transition-colors">{chat}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="mt-6">
            <div className="px-3 py-2 text-[11px] font-bold text-[#555] uppercase tracking-wider">Yesterday</div>
            <div className="space-y-0.5">
              {[
                { text: 'is it better. can you mak...', icon: ImageIcon },
                { text: 'is it better. can you mak...', icon: Zap },
                { text: 'Behave like an expert in...', icon: Zap }
              ].map((chat, i) => (
                <div key={i} className="group flex items-center gap-3 px-3 py-2 text-sm hover:bg-white/5 rounded-[10px] cursor-pointer group transition-colors">
                  <chat.icon size={15} className="text-[#555] group-hover:text-[#888] transition-colors" />
                  <span className="truncate flex-1 text-[#888] group-hover:text-[#ddd] transition-colors">{chat.text}</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="p-4 border-t border-[#252525] bg-[#161616]">
          <div className="flex items-center gap-3 mb-5 cursor-pointer hover:bg-white/5 p-2 rounded-[10px] transition-colors group">
            <div className="w-8 h-8 bg-[#2d4d3a] rounded-full flex items-center justify-center overflow-hidden border border-[#3a5a4a]/30">
               <img src="https://api.dicebear.com/7.x/avataaars/svg?seed=paras&backgroundColor=2d4d3a" alt="avatar" className="w-full h-full object-cover" />
            </div>
            <span className="text-xs text-[#888] group-hover:text-[#eee] transition-colors truncate">parasaajaykumar@gmail.com</span>
          </div>
          <div className="flex gap-3 text-[10.5px] font-medium text-[#555]">
             <a href="#" className="hover:text-[#888] transition-colors">Terms of Use</a>
             <a href="#" className="hover:text-[#888] transition-colors">Privacy Policy</a>
             <a href="#" className="hover:text-[#888] transition-colors">Cookies</a>
          </div>
        </div>
      </aside>

      {/* Toggle Button when sidebar is closed */}
      {!isSidebarOpen && (
        <button 
          onClick={() => setIsSidebarOpen(true)}
          className="fixed top-4 left-4 z-10 p-2 text-gray-500 hover:text-white hover:bg-white/5 rounded-md"
        >
          <PanelLeft size={20} />
        </button>
      )}

      {/* Main Content */}
      <main className="flex-1 flex flex-col items-center relative overflow-hidden">
        {/* Top Header */}
        <header className="w-full p-4 flex justify-start items-center">
           <button className="flex items-center gap-2 px-3 py-2 text-sm text-[#eee] hover:bg-white/[0.04] rounded-[10px] transition-all">
             <Swords size={18} className="text-gray-400" />
             <span className="font-medium">Battle Mode</span>
             <ChevronDown size={14} className="text-[#666]" />
           </button>
        </header>

        {/* Content Area */}
        <div className="flex-1 w-full max-w-4xl flex flex-col p-4 overflow-y-auto custom-scrollbar">
          {messages.length === 0 ? (
            <div className="flex-1 flex flex-col items-center justify-center mb-20 animate-in fade-in duration-700">
              <h1 className="text-[72px] font-serif text-[#e8e4db]/90 mb-14 italic tracking-tight font-normal opacity-90">What would you like to do?</h1>
              <InputSection 
                value={input} 
                onChange={setInput} 
                onSend={handleSend}
              />
            </div>
          ) : (
            <div className="space-y-8 pb-32">
              {messages.map((msg) => (
                <div key={msg.id} className={cn(
                  "flex gap-4",
                  msg.role === 'user' ? "justify-end" : "justify-start"
                )}>
                  {msg.role === 'assistant' && (
                    <div className="w-8 h-8 rounded bg-orange-500 flex-shrink-0 flex items-center justify-center text-white">
                      <Zap size={18} fill="currentColor" />
                    </div>
                  )}
                  <div className={cn(
                    "max-w-[85%] rounded-2xl p-4",
                    msg.role === 'user' 
                      ? "bg-[#2a2a2a] text-white" 
                      : "bg-[#171717] border border-[#2a2a2a] text-gray-200"
                  )}>
                    <p className="text-sm leading-relaxed">{msg.content}</p>
                    {msg.sql && (
                      <div className="mt-4 rounded-lg bg-[#0d0d0d] p-4 border border-[#333] font-mono text-sm overflow-x-auto">
                        <pre className="text-blue-400">
                          <code>{msg.sql}</code>
                        </pre>
                        <div className="mt-2 flex justify-end">
                           <button className="text-[10px] text-gray-500 hover:text-white uppercase tracking-wider font-bold px-2 py-1 rounded hover:bg-white/5">Copy Code</button>
                        </div>
                      </div>
                    )}
                  </div>
                  {msg.role === 'user' && (
                    <div className="w-8 h-8 rounded-full bg-emerald-600 flex-shrink-0 flex items-center justify-center text-xs">
                      P
                    </div>
                  )}
                </div>
              ))}
              <div className="fixed bottom-0 left-0 right-0 p-8 flex justify-center bg-gradient-to-t from-[#1e1e1e] via-[#1e1e1e] to-transparent pointer-events-none">
                 <div className="w-full max-w-3xl pointer-events-auto">
                    <InputSection 
                      value={input} 
                      onChange={setInput} 
                      onSend={handleSend}
                    />
                 </div>
              </div>
            </div>
          )}
        </div>
      </main>

      <style>{`
        .custom-scrollbar::-webkit-scrollbar {
          width: 6px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: transparent;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: #333;
          border-radius: 10px;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb:hover {
          background: #444;
        }
      `}</style>
    </div>
  );
};

const InputSection: React.FC<{
  value: string;
  onChange: (val: string) => void;
  onSend: () => void;
}> = ({ value, onChange, onSend }) => {
  return (
    <div className="w-full bg-[#2a2a29] rounded-[24px] border border-[#3a3a39] shadow-2xl focus-within:border-[#4a4a49] transition-all overflow-hidden">
      <textarea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            onSend();
          }
        }}
        placeholder="Ask anything..."
        className="w-full bg-transparent border-none focus:ring-0 text-[#e5e5e5] placeholder-gray-500/80 p-6 pt-8 text-lg resize-none min-h-[140px] focus:outline-none"
      />
      <div className="flex items-center justify-between px-4 pb-4 pt-2">
        <div className="flex items-center gap-2">
          <button className="flex items-center gap-2 px-4 py-2 rounded-[12px] bg-white/[0.04] hover:bg-white/[0.08] text-sm font-medium text-gray-200 transition-colors">
            <Paperclip size={18} className="text-gray-400" />
            <span>Add files</span>
          </button>
          
          <div className="flex items-center gap-0.5 ml-1">
            <IconButton icon={<Zap size={18} className="scale-x-[-1]" />} active color="text-amber-500 bg-amber-500/10" />
            <IconButton icon={<Globe size={18} />} />
            <IconButton icon={<ImageIcon size={18} />} />
            <IconButton icon={<Code size={18} />} />
            <IconButton icon={<Play size={18} />} />
          </div>
        </div>
        
        <div className="flex items-center gap-1.5">
          <button className="p-2.5 text-gray-500 hover:text-gray-300 transition-colors">
            <Monitor size={22} strokeWidth={1.5} />
          </button>
          <button 
            onClick={onSend}
            disabled={!value.trim()}
            className={cn(
              "p-2.5 rounded-[14px] transition-all",
              value.trim() ? "bg-[#3e3e3d] text-white hover:bg-[#4a4a49]" : "text-[#444] bg-transparent"
            )}
          >
            <ArrowRight size={26} strokeWidth={1.5} />
          </button>
        </div>
      </div>
    </div>
  );
};

const IconButton: React.FC<{ icon: React.ReactNode; active?: boolean; color?: string }> = ({ icon, active, color }) => (
  <button className={cn(
    "p-2.5 rounded-[10px] transition-colors",
    active ? (color || "text-white bg-white/[0.08]") : "text-gray-500 hover:bg-white/[0.04] hover:text-gray-400"
  )}>
    {icon}
  </button>
);

export default App;
