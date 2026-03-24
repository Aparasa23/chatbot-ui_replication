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
<<<<<<< HEAD
  Zap
=======
  Database,
  Copy,
  ThumbsUp,
  ThumbsDown,
  Heart,
  BarChart3,
  Table as TableIcon,
  GitBranch,
  AlertTriangle,
  CheckCircle,
  Shield,
  DollarSign,
  Lightbulb,
  RefreshCw
>>>>>>> 7d26faf (Updated)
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
<<<<<<< HEAD
  timestamp: Date;
}

=======
  sql?: string;
  explanation?: string;
  confidence_score?: number;
  tables_involved?: string[];
  validation_status?: string;
  risk_level?: string;
  cost_estimate?: string;
  follow_up_questions?: string[];
  timestamp: Date;
}

interface TableSchema {
  table_name: string;
  description: string;
  columns: Array<{
    name: string;
    type: string;
    description: string;
  }>;
  row_count?: number;
}

interface Relation {
  from_table: string;
  from_column: string;
  to_table: string;
  to_column: string;
  relation_type: string;
  description: string;
}

interface BusinessTerm {
  term: string;
  definition: string;
  synonyms: string[];
  calculation?: string;
}

>>>>>>> 7d26faf (Updated)
export default function App() {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState<Message[]>([]);
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
<<<<<<< HEAD
  const textareaRef = useRef<HTMLTextAreaElement>(null);

=======
  const [activeTab, setActiveTab] = useState<'chat' | 'schema' | 'context'>('chat');
  const [feedback, setFeedback] = useState<Record<string, 'up' | 'down'>>({});
  const [isLoading, setIsLoading] = useState(false);
  const [schema, setSchema] = useState<Record<string, TableSchema>>({});
  const [relations, setRelations] = useState<Relation[]>([]);
  const [glossary, setGlossary] = useState<Record<string, BusinessTerm>>({});
  const [contextLoaded, setContextLoaded] = useState(false);
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const API_BASE_URL = 'http://localhost:8000';

  // Load schema and context on mount
  useEffect(() => {
    loadContext();
  }, []);

>>>>>>> 7d26faf (Updated)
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

<<<<<<< HEAD
  const handleSendMessage = () => {
    if (!input.trim()) return;
=======
  const loadContext = async () => {
    try {
      // Load schema
      const schemaRes = await fetch(`${API_BASE_URL}/api/schema`);
      const schemaData = await schemaRes.json();
      
      if (schemaData.tables) {
        setSchema(schemaData.tables);
        setRelations(schemaData.relations || []);
        setGlossary(schemaData.business_glossary || {});
        setContextLoaded(true);
      }

      // Load suggestions
      const suggestionsRes = await fetch(`${API_BASE_URL}/api/suggestions`);
      const suggestionsData = await suggestionsRes.json();
      setSuggestions(suggestionsData.suggestions || []);

    } catch (error) {
      console.error('Failed to load context:', error);
      // Use mock data if API fails
      loadMockContext();
    }
  };

  const loadMockContext = () => {
    // Mock data for demo without backend
    setSchema({
      expenses: {
        table_name: 'expenses',
        description: 'Employee expense transactions',
        columns: [
          { name: 'id', type: 'INTEGER', description: 'Unique expense ID' },
          { name: 'employee_id', type: 'INTEGER', description: 'Employee who submitted' },
          { name: 'department_id', type: 'INTEGER', description: 'Department code' },
          { name: 'amount', type: 'NUMERIC', description: 'Expense amount in USD' },
          { name: 'category', type: 'STRING', description: 'Expense category' },
          { name: 'expense_date', type: 'DATE', description: 'Date of expense' },
          { name: 'status', type: 'STRING', description: 'Approval status' }
        ],
        row_count: 1250000
      },
      employees: {
        table_name: 'employees',
        description: 'Employee master data',
        columns: [
          { name: 'id', type: 'INTEGER', description: 'Unique employee ID' },
          { name: 'employee_name', type: 'STRING', description: 'Full name' },
          { name: 'email', type: 'STRING', description: 'Corporate email' },
          { name: 'department_id', type: 'INTEGER', description: 'Department assignment' },
          { name: 'employment_status', type: 'STRING', description: 'Active/inactive' }
        ],
        row_count: 15000
      },
      departments: {
        table_name: 'departments',
        description: 'Department organizational structure',
        columns: [
          { name: 'id', type: 'INTEGER', description: 'Unique department ID' },
          { name: 'department_name', type: 'STRING', description: 'Department name' },
          { name: 'budget_center', type: 'STRING', description: 'Budget center code' }
        ],
        row_count: 150
      },
      budgets: {
        table_name: 'budgets',
        description: 'Department budgets by period',
        columns: [
          { name: 'id', type: 'INTEGER', description: 'Unique budget ID' },
          { name: 'department_id', type: 'INTEGER', description: 'Department ID' },
          { name: 'budget_amount', type: 'NUMERIC', description: 'Budgeted amount' },
          { name: 'fiscal_year', type: 'INTEGER', description: 'Fiscal year' }
        ],
        row_count: 2400
      },
      vendors: {
        table_name: 'vendors',
        description: 'Vendor/supplier master data',
        columns: [
          { name: 'id', type: 'INTEGER', description: 'Unique vendor ID' },
          { name: 'vendor_name', type: 'STRING', description: 'Vendor company name' },
          { name: 'vendor_type', type: 'STRING', description: 'Type of vendor' },
          { name: 'is_preferred', type: 'BOOLEAN', description: 'Preferred vendor' }
        ],
        row_count: 5000
      }
    });

    setRelations([
      {
        from_table: 'expenses',
        from_column: 'employee_id',
        to_table: 'employees',
        to_column: 'id',
        relation_type: 'many_to_one',
        description: 'Each expense belongs to one employee'
      },
      {
        from_table: 'expenses',
        from_column: 'department_id',
        to_table: 'departments',
        to_column: 'id',
        relation_type: 'many_to_one',
        description: 'Each expense is charged to one department'
      },
      {
        from_table: 'employees',
        from_column: 'department_id',
        to_table: 'departments',
        to_column: 'id',
        relation_type: 'many_to_one',
        description: 'Each employee belongs to one department'
      }
    ]);

    setGlossary({
      total_expenses: {
        term: 'Total Expenses',
        definition: 'Sum of all expense amounts in a given period',
        synonyms: ['total spend', 'total cost'],
        calculation: 'SUM(expenses.amount)'
      },
      budget_variance: {
        term: 'Budget Variance',
        definition: 'Difference between budgeted amount and actual expenses',
        synonyms: ['variance', 'overspend'],
        calculation: 'budget_amount - SUM(actual_expenses)'
      },
      active_employee: {
        term: 'Active Employee',
        definition: 'Employee currently employed with active status',
        synonyms: ['current employee'],
        calculation: "employment_status = 'active'"
      }
    });

    setSuggestions([
      "Show total expenses by department for last quarter",
      "Find top 10 vendors by total spend",
      "Compare budget vs actual expenses by month",
      "List employees with expenses over $5000",
      "Show expense trends by category for 2024"
    ]);

    setContextLoaded(true);
  };

  const handleSendMessage = async (textOverride?: string) => {
    const textToSend = textOverride || input;
    if (!textToSend.trim()) return;
>>>>>>> 7d26faf (Updated)

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
<<<<<<< HEAD
      content: input,
=======
      content: textToSend,
>>>>>>> 7d26faf (Updated)
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
<<<<<<< HEAD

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
=======
    setIsLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: textToSend,
          conversation_id: null
        }),
      });

      if (!response.ok) {
        throw new Error('API request failed');
      }

      const data = await response.json();

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: data.explanation || 'Query processed successfully',
        sql: data.sql,
        explanation: data.explanation,
        confidence_score: data.confidence_score,
        tables_involved: data.tables_involved,
        validation_status: data.validation_status,
        risk_level: data.risk_level,
        cost_estimate: data.cost_estimate,
        follow_up_questions: data.follow_up_questions,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      
      // Fallback to mock response
      const mockResponse: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: generateMockExplanation(textToSend),
        sql: generateMockSQL(textToSend),
        confidence_score: 0.85,
        tables_involved: ['expenses', 'departments'],
        validation_status: 'valid',
        risk_level: 'low',
        cost_estimate: '$0.01 - $0.10',
        follow_up_questions: [
          "Show this by month instead",
          "Compare with previous period",
          "Break down by category"
        ],
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, mockResponse]);
    } finally {
      setIsLoading(false);
    }
>>>>>>> 7d26faf (Updated)
  };

  const generateMockSQL = (query: string) => {
    const q = query.toLowerCase();
<<<<<<< HEAD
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
=======
    if (q.includes('department')) {
      return `SELECT 
    d.department_name,
    SUM(e.amount) as total_expenses,
    COUNT(e.id) as expense_count,
    AVG(e.amount) as avg_expense
FROM expenses e
JOIN departments d ON e.department_id = d.id
WHERE e.expense_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 3 MONTH)
GROUP BY d.department_name
ORDER BY total_expenses DESC;`;
    } else if (q.includes('vendor')) {
      return `SELECT 
    v.vendor_name,
    SUM(e.amount) as total_spend,
    COUNT(e.id) as transaction_count
FROM expenses e
JOIN vendors v ON e.vendor_id = v.id
GROUP BY v.vendor_name
ORDER BY total_spend DESC
LIMIT 10;`;
    } else if (q.includes('budget')) {
      return `SELECT 
    d.department_name,
    b.budget_amount,
    SUM(e.amount) as actual_expenses,
    b.budget_amount - SUM(e.amount) as variance
FROM budgets b
JOIN departments d ON b.department_id = d.id
LEFT JOIN expenses e ON d.id = e.department_id
GROUP BY d.department_name, b.budget_amount
ORDER BY variance ASC;`;
    } else {
      return `SELECT * FROM expenses LIMIT 100;`;
    }
  };

  const generateMockExplanation = (_query: string) => {
    return "This query analyzes expense data with appropriate joins and aggregations. The SQL follows best practices for BigQuery and includes proper filtering and grouping.";
  };

  const handleFeedback = (messageId: string, type: 'up' | 'down') => {
    setFeedback(prev => ({ ...prev, [messageId]: type }));
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
  };

  return (
    <div className="flex h-screen bg-[#ffffff] text-[#1a1a1a] font-sans overflow-hidden">
      {/* Sidebar */}
      <aside className={cn(
        "flex flex-col bg-[#f5f5f4] border-r border-[#e5e5e5] transition-all duration-300 h-full",
        isSidebarOpen ? "w-[280px]" : "w-0 overflow-hidden border-none"
>>>>>>> 7d26faf (Updated)
      )}>
        {/* Sidebar Header */}
        <div className="p-4 flex flex-col gap-4">
          <div className="flex items-center justify-between">
<<<<<<< HEAD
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
=======
            <button className="flex items-center gap-2 px-3 py-2 rounded-xl border border-[#e5e5e5] bg-white hover:bg-[#f5f5f4] transition-all text-sm font-medium shadow-sm">
              <div className="bg-[#cc0000] p-1.5 rounded-lg">
                <Heart className="w-4 h-4 text-white fill-white" />
              </div>
              <span className="font-bold text-[16px] tracking-tight text-[#111111]">Text2SQL Platform</span>
              <ChevronDown className="w-4 h-4 text-[#8a8987] ml-1" />
            </button>
            <button 
              onClick={() => setIsSidebarOpen(false)}
              className="p-1.5 text-[#8a8987] hover:text-[#1a1a1a] hover:bg-[#ececeb] rounded-md"
>>>>>>> 7d26faf (Updated)
            >
              <LayoutPanelLeft className="w-4.5 h-4.5" />
            </button>
          </div>

<<<<<<< HEAD
          <div className="space-y-1">
            <button className="flex items-center gap-3 w-full px-3 py-2 text-[#8a8987] hover:text-[#ececec] hover:bg-[#242321] rounded-lg transition-colors text-sm">
              <Plus className="w-4.5 h-4.5" />
              <span>New Chat</span>
            </button>

            <button className="flex items-center gap-3 w-full px-3 py-2 text-[#8a8987] hover:text-[#ececec] hover:bg-[#242321] rounded-lg transition-colors text-sm">
=======
          <div className="space-y-1.5 px-1">
            <button className="flex items-center gap-3 w-full px-4 py-2.5 bg-[#cc0000] text-white hover:bg-[#b30000] rounded-xl transition-all text-sm font-bold shadow-sm active:scale-95 group">
              <Plus className="w-4.5 h-4.5 group-hover:rotate-90 transition-transform duration-300" />
              <span>New Query</span>
            </button>

            <button className="flex items-center gap-3 w-full px-4 py-2.5 text-[#555555] hover:text-[#cc0000] hover:bg-[#fff1f1] rounded-xl transition-all text-sm font-bold border border-transparent hover:border-[#ffcccc]">
>>>>>>> 7d26faf (Updated)
              <Search className="w-4.5 h-4.5" />
              <span>Search</span>
            </button>
          </div>
        </div>

<<<<<<< HEAD
        {/* Sidebar History (Empty as requested) */}
        <div className="flex-1 px-4 pt-6 overflow-y-auto">
          <div className="text-[11px] font-bold text-[#6a6967] uppercase tracking-widest mb-4 px-3">
            Today
          </div>
          <div className="px-3 py-4 text-xs text-[#6a6967] italic font-medium">
            No history yet
          </div>
=======
        {/* Sidebar Tabs */}
        <div className="flex gap-1 px-4 mt-2">
          <button
            onClick={() => setActiveTab('chat')}
            className={cn(
              "flex-1 py-2 text-xs font-bold rounded-lg transition-all",
              activeTab === 'chat' 
                ? "bg-[#cc0000] text-white" 
                : "text-[#555555] hover:bg-[#ececeb]"
            )}
          >
            Chat
          </button>
          <button
            onClick={() => setActiveTab('schema')}
            className={cn(
              "flex-1 py-2 text-xs font-bold rounded-lg transition-all",
              activeTab === 'schema' 
                ? "bg-[#cc0000] text-white" 
                : "text-[#555555] hover:bg-[#ececeb]"
            )}
          >
            Schema
          </button>
          <button
            onClick={() => setActiveTab('context')}
            className={cn(
              "flex-1 py-2 text-xs font-bold rounded-lg transition-all",
              activeTab === 'context' 
                ? "bg-[#cc0000] text-white" 
                : "text-[#555555] hover:bg-[#ececeb]"
            )}
          >
            Context
          </button>
        </div>

        {/* Sidebar Content */}
        <div className="flex-1 overflow-y-auto px-4 py-4">
          {activeTab === 'chat' && (
            <div className="space-y-3">
              <div className="text-[11px] font-black text-[#cc0000] uppercase tracking-widest mb-2">
                Recent Queries
              </div>
              {messages.length === 0 ? (
                <div className="text-xs text-[#8a8987] italic">No recent queries</div>
              ) : (
                messages.slice(-5).map((m) => (
                  <div key={m.id} className="text-xs text-[#555555] truncate py-1">
                    {m.content}
                  </div>
                ))
              )}
            </div>
          )}

          {activeTab === 'schema' && (
            <div className="space-y-3">
              <div className="text-[11px] font-black text-[#cc0000] uppercase tracking-widest mb-2">
                Tables ({Object.keys(schema).length})
              </div>
              {Object.values(schema).map((table) => (
                <div key={table.table_name} className="bg-white rounded-lg p-3 border border-[#e5e5e5]">
                  <div className="flex items-center gap-2 mb-2">
                    <TableIcon className="w-3.5 h-3.5 text-[#cc0000]" />
                    <span className="text-xs font-bold text-[#1a1a1a]">{table.table_name}</span>
                  </div>
                  <div className="text-[10px] text-[#8a8987] mb-1">{table.description}</div>
                  <div className="text-[10px] text-[#555555]">{table.columns.length} columns</div>
                  {table.row_count && (
                    <div className="text-[10px] text-[#555555]">{(table.row_count / 1000).toFixed(0)}K rows</div>
                  )}
                </div>
              ))}
            </div>
          )}

          {activeTab === 'context' && (
            <div className="space-y-4">
              <div className="flex items-center gap-2">
                {contextLoaded ? (
                  <CheckCircle className="w-4 h-4 text-green-600" />
                ) : (
                  <RefreshCw className="w-4 h-4 text-[#cc0000] animate-spin" />
                )}
                <span className="text-xs font-bold text-[#1a1a1a]">
                  {contextLoaded ? 'Context Loaded' : 'Loading Context...'}
                </span>
              </div>

              <div className="bg-white rounded-lg p-3 border border-[#e5e5e5]">
                <div className="text-[11px] font-black text-[#cc0000] uppercase tracking-widest mb-2">
                  Schema Status
                </div>
                <div className="space-y-2 text-xs">
                  <div className="flex justify-between">
                    <span className="text-[#555555]">Tables:</span>
                    <span className="font-bold text-[#1a1a1a]">{Object.keys(schema).length}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-[#555555]">Relations:</span>
                    <span className="font-bold text-[#1a1a1a]">{relations.length}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-[#555555]">Business Terms:</span>
                    <span className="font-bold text-[#1a1a1a]">{Object.keys(glossary).length}</span>
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-lg p-3 border border-[#e5e5e5]">
                <div className="text-[11px] font-black text-[#cc0000] uppercase tracking-widest mb-2">
                  Business Glossary
                </div>
                {Object.values(glossary).slice(0, 3).map((term) => (
                  <div key={term.term} className="mb-3 last:mb-0">
                    <div className="text-xs font-bold text-[#1a1a1a]">{term.term}</div>
                    <div className="text-[10px] text-[#555555] mt-1">{term.definition}</div>
                  </div>
                ))}
              </div>

              <div className="bg-white rounded-lg p-3 border border-[#e5e5e5]">
                <div className="text-[11px] font-black text-[#cc0000] uppercase tracking-widest mb-2">
                  Relationships
                </div>
                {relations.slice(0, 3).map((rel, idx) => (
                  <div key={idx} className="flex items-center gap-2 text-[10px] text-[#555555] mb-2 last:mb-0">
                    <GitBranch className="w-3 h-3 text-[#cc0000]" />
                    <span>{rel.from_table}.{rel.from_column}</span>
                    <ArrowRight className="w-3 h-3" />
                    <span>{rel.to_table}.{rel.to_column}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
>>>>>>> 7d26faf (Updated)
        </div>

        {/* Sidebar Footer */}
        <div className="p-4 pb-6 mt-auto">
<<<<<<< HEAD
          <div className="flex flex-wrap gap-x-4 gap-y-2 text-[11px] text-[#6a6967] px-2">
            <button className="hover:text-[#8a8987]">Terms of Use</button>
            <button className="hover:text-[#8a8987]">Privacy Policy</button>
            <button className="hover:text-[#8a8987]">Cookies</button>
=======
          <div className="flex flex-wrap gap-x-4 gap-y-2 text-[11px] text-[#8a8987] px-2">
            <button className="hover:text-[#1a1a1a]">Documentation</button>
            <button className="hover:text-[#1a1a1a]">Support</button>
>>>>>>> 7d26faf (Updated)
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 flex flex-col relative overflow-hidden h-full">
        {/* Header */}
<<<<<<< HEAD
        <header className="flex items-center justify-between p-4 h-14">
=======
        <header className="flex items-center justify-between p-4 h-14 border-b border-[#e5e5e5]">
>>>>>>> 7d26faf (Updated)
          <div className="flex items-center">
            {!isSidebarOpen && (
              <button 
                onClick={() => setIsSidebarOpen(true)}
<<<<<<< HEAD
                className="p-1.5 mr-2 text-[#8a8987] hover:text-[#ececec] hover:bg-[#242321] rounded-md"
=======
                className="p-1.5 mr-2 text-[#8a8987] hover:text-[#1a1a1a] hover:bg-[#f5f5f4] rounded-md"
>>>>>>> 7d26faf (Updated)
              >
                <LayoutPanelLeft className="w-4.5 h-4.5" />
              </button>
            )}
<<<<<<< HEAD
            <button className="flex items-center gap-1.5 px-3 py-1 text-[13px] text-[#8a8987] hover:text-[#ececec] hover:bg-[#242321] rounded-md font-semibold transition-colors">
              ⚔️ Battle Mode <ChevronDown className="w-3.5 h-3.5" />
            </button>
          </div>
=======
            <button className="flex items-center gap-2 px-3 py-1.5 text-[14px] text-[#555555] hover:text-[#cc0000] hover:bg-[#fff1f1] rounded-lg font-bold transition-all border border-transparent hover:border-[#ffcccc]">
              <Database className="w-4 h-4 text-[#cc0000]" /> 
              Expense Forecasting <ChevronDown className="w-3.5 h-3.5" />
            </button>
          </div>
          <div className="flex items-center gap-3">
            <div className={cn(
              "flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-bold",
              contextLoaded 
                ? "bg-green-50 text-green-700" 
                : "bg-yellow-50 text-yellow-700"
            )}>
              {contextLoaded ? (
                <CheckCircle className="w-3.5 h-3.5" />
              ) : (
                <RefreshCw className="w-3.5 h-3.5 animate-spin" />
              )}
              <span>{contextLoaded ? 'Ready' : 'Loading'}</span>
            </div>
          </div>
>>>>>>> 7d26faf (Updated)
        </header>

        {/* Chat / Content View */}
        <div className="flex-1 overflow-y-auto flex flex-col">
          {messages.length === 0 ? (
<<<<<<< HEAD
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
=======
            <div className="flex flex-col items-center justify-center h-full max-w-2xl mx-auto w-full px-4 mt-24">
              <div className="bg-[#cc0000]/10 p-6 rounded-[24px] mb-8 animate-pulse">
                <Heart className="w-16 h-16 text-[#cc0000] fill-[#cc0000]" />
              </div>
              <h1 className="text-[36px] md:text-[48px] text-[#111111] mb-4 text-center leading-tight font-bold tracking-tight">
                Text-to-SQL Assistant
              </h1>
              <p className="text-[16px] text-[#555555] mb-8 text-center max-w-md">
                Ask questions about expenses, budgets, and forecasts in natural language
              </p>
              
              {/* Quick suggestions */}
              <div className="flex flex-wrap gap-2 justify-center max-w-2xl">
                {suggestions.slice(0, 4).map((s, idx) => (
                  <button
                    key={idx}
                    onClick={() => handleSendMessage(s)}
                    className="px-4 py-2.5 bg-white border border-[#e5e5e5] hover:border-[#cc0000] hover:bg-[#fff1f1] text-[13px] text-[#555555] rounded-xl transition-all font-medium"
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="w-full max-w-4xl mx-auto px-4 py-8 space-y-10 pb-64">
>>>>>>> 7d26faf (Updated)
              {messages.map((m) => (
                <div key={m.id} className={cn(
                  "flex gap-5",
                  m.role === 'user' ? "flex-row-reverse" : "flex-row"
                )}>
                  <div className={cn(
<<<<<<< HEAD
                    "w-9 h-9 rounded-full flex items-center justify-center flex-shrink-0 mt-1 shadow-sm",
                    m.role === 'assistant' 
                      ? "bg-[#2a2927] border border-[#333230]" 
                      : "bg-emerald-800/80 border border-emerald-700/50"
                  )}>
                    {m.role === 'assistant' ? (
                      <Zap className="w-5 h-5 text-emerald-400 fill-emerald-400" />
                    ) : (
                      <User className="w-5 h-5 text-emerald-100" />
=======
                    "w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0 mt-1 shadow-md transition-all",
                    m.role === 'assistant' 
                      ? "bg-white border border-[#e5e5e5] text-[#cc0000]" 
                      : "bg-[#cc0000] text-white"
                  )}>
                    {m.role === 'assistant' ? (
                      <BarChart3 className="w-5 h-5 fill-[#cc0000]/10" />
                    ) : (
                      <User className="w-5 h-5" />
>>>>>>> 7d26faf (Updated)
                    )}
                  </div>
                  
                  <div className={cn(
                    "flex-1",
                    m.role === 'user' ? "text-right" : "text-left"
                  )}>
                    <div className={cn(
<<<<<<< HEAD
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
=======
                      "inline-block rounded-2xl p-4 md:p-5 group relative",
                      m.role === 'user' 
                        ? "bg-[#f5f5f4] text-[#1a1a1a] border border-[#e5e5e5]" 
                        : "bg-transparent text-[#1a1a1a] border border-transparent"
                    )}>
                      {m.role === 'user' ? (
                        <p className="whitespace-pre-wrap text-[15px] leading-relaxed">{m.content}</p>
                      ) : (
                        <div className="space-y-4">
                          {/* SQL Code */}
                          {m.sql && (
                            <div className="relative group/code">
                              <div className="flex items-center gap-2 text-xs text-[#8a8987] font-bold uppercase tracking-widest mb-2">
                                <Code className="w-3.5 h-3.5" />
                                Generated SQL
                              </div>
                              <pre className="bg-[#f8f9fa] p-5 rounded-xl overflow-x-auto text-blue-700 font-mono text-sm border border-[#e9ecef] leading-relaxed shadow-sm">
                                <code>{m.sql}</code>
                              </pre>
                              <button 
                                className="absolute top-3 right-3 opacity-0 group-hover/code:opacity-100 p-2 bg-white border border-[#e5e5e5] shadow-sm rounded-md text-xs text-[#8a8987] hover:text-[#1a1a1a] transition-all"
                                onClick={() => copyToClipboard(m.sql!)}
                              >
                                <Copy className="w-3.5 h-3.5" />
                              </button>
                            </div>
                          )}

                          {/* Metadata */}
                          <div className="flex flex-wrap gap-2">
                            {m.confidence_score && (
                              <div className="flex items-center gap-1.5 px-3 py-1.5 bg-blue-50 rounded-full text-xs font-bold text-blue-700">
                                <CheckCircle className="w-3.5 h-3.5" />
                                <span>Confidence: {(m.confidence_score * 100).toFixed(0)}%</span>
                              </div>
                            )}
                            {m.validation_status && (
                              <div className={cn(
                                "flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-bold",
                                m.validation_status === 'valid' 
                                  ? "bg-green-50 text-green-700" 
                                  : "bg-red-50 text-red-700"
                              )}>
                                {m.validation_status === 'valid' ? (
                                  <CheckCircle className="w-3.5 h-3.5" />
                                ) : (
                                  <AlertTriangle className="w-3.5 h-3.5" />
                                )}
                                <span className="capitalize">{m.validation_status}</span>
                              </div>
                            )}
                            {m.risk_level && (
                              <div className={cn(
                                "flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-bold",
                                m.risk_level === 'low' 
                                  ? "bg-green-50 text-green-700" 
                                  : m.risk_level === 'medium'
                                  ? "bg-yellow-50 text-yellow-700"
                                  : "bg-red-50 text-red-700"
                              )}>
                                <Shield className="w-3.5 h-3.5" />
                                <span className="capitalize">{m.risk_level} risk</span>
                              </div>
                            )}
                            {m.cost_estimate && (
                              <div className="flex items-center gap-1.5 px-3 py-1.5 bg-purple-50 rounded-full text-xs font-bold text-purple-700">
                                <DollarSign className="w-3.5 h-3.5" />
                                <span>Est. {m.cost_estimate}</span>
                              </div>
                            )}
                          </div>

                          {/* Tables Involved */}
                          {m.tables_involved && m.tables_involved.length > 0 && (
                            <div className="flex items-center gap-2 flex-wrap">
                              <span className="text-xs text-[#8a8987] font-bold uppercase tracking-widest">Tables:</span>
                              {m.tables_involved.map((table, idx) => (
                                <span key={idx} className="px-2.5 py-1 bg-[#f5f5f4] border border-[#e5e5e5] rounded-md text-xs text-[#555555] font-medium">
                                  {table}
                                </span>
                              ))}
                            </div>
                          )}

                          {/* Follow-up Questions */}
                          {m.follow_up_questions && m.follow_up_questions.length > 0 && (
                            <div className="bg-[#f8f9fa] rounded-xl p-4 border border-[#e9ecef]">
                              <div className="flex items-center gap-2 text-xs text-[#8a8987] font-bold uppercase tracking-widest mb-3">
                                <Lightbulb className="w-3.5 h-3.5" />
                                Follow-up Questions
                              </div>
                              <div className="space-y-2">
                                {m.follow_up_questions.map((q, idx) => (
                                  <button
                                    key={idx}
                                    onClick={() => handleSendMessage(q)}
                                    className="block w-full text-left px-3 py-2 text-sm text-[#555555] hover:text-[#cc0000] hover:bg-[#fff1f1] rounded-lg transition-all"
                                  >
                                    {q}
                                  </button>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Feedback */}
                          <div className="flex items-center gap-2 pt-2 border-t border-[#e5e5e5]">
                            <button 
                              onClick={() => handleFeedback(m.id, 'up')}
                              className={cn(
                                "p-1.5 rounded-md hover:bg-[#f5f5f4] transition-colors",
                                feedback[m.id] === 'up' ? "text-green-600 bg-green-50" : "text-[#8a8987]"
                              )}
                            >
                              <ThumbsUp className="w-3.5 h-3.5" />
                            </button>
                            <button 
                              onClick={() => handleFeedback(m.id, 'down')}
                              className={cn(
                                "p-1.5 rounded-md hover:bg-[#f5f5f4] transition-colors",
                                feedback[m.id] === 'down' ? "text-red-600 bg-red-50" : "text-[#8a8987]"
                              )}
                            >
                              <ThumbsDown className="w-3.5 h-3.5" />
                            </button>
                          </div>
                        </div>
>>>>>>> 7d26faf (Updated)
                      )}
                    </div>
                  </div>
                </div>
              ))}
<<<<<<< HEAD
=======
              
              {isLoading && (
                <div className="flex gap-5">
                  <div className="w-10 h-10 rounded-xl bg-white border border-[#e5e5e5] flex items-center justify-center">
                    <RefreshCw className="w-5 h-5 text-[#cc0000] animate-spin" />
                  </div>
                  <div className="flex-1">
                    <div className="bg-transparent p-4">
                      <div className="flex items-center gap-2 text-[#555555]">
                        <RefreshCw className="w-4 h-4 animate-spin" />
                        <span className="text-sm">Processing query...</span>
                      </div>
                    </div>
                  </div>
                </div>
              )}
>>>>>>> 7d26faf (Updated)
            </div>
          )}
        </div>

<<<<<<< HEAD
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
=======
        {/* Bottom Input */}
        <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-white via-white to-transparent pt-24 pb-8 flex flex-col items-center px-4">
          <div className="w-full max-w-[680px] flex flex-col gap-4">
            <ChatInput 
              value={input} 
              onChange={setInput} 
              onSend={() => handleSendMessage()} 
              textareaRef={textareaRef}
              isLoading={isLoading}
            />
          </div>
        </div>
>>>>>>> 7d26faf (Updated)
      </main>
    </div>
  );
}

function ChatInput({ 
  value, 
  onChange, 
  onSend, 
<<<<<<< HEAD
  textareaRef 
=======
  textareaRef,
  isLoading
>>>>>>> 7d26faf (Updated)
}: { 
  value: string; 
  onChange: (v: string) => void; 
  onSend: () => void;
  textareaRef: React.RefObject<HTMLTextAreaElement | null>;
<<<<<<< HEAD
=======
  isLoading: boolean;
>>>>>>> 7d26faf (Updated)
}) {
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      onSend();
    }
  };

  return (
<<<<<<< HEAD
    <div className="relative bg-[#262524] rounded-[20px] border border-[#333230] shadow-2xl focus-within:border-[#4a4947] focus-within:ring-1 focus-within:ring-[#4a4947]/30 transition-all duration-200">
      <textarea
        ref={textareaRef}
        rows={1}
        placeholder="Ask anything..."
        className="w-full bg-transparent border-none focus:ring-0 text-[#ececec] placeholder-[#7a7977] px-5 py-5 resize-none min-h-[64px] max-h-[300px] text-[16px] leading-relaxed"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={handleKeyDown}
=======
    <div className="relative bg-white rounded-[20px] border border-[#e5e5e5] shadow-[0_8px_30px_rgb(0,0,0,0.04)] focus-within:border-[#d1d1d1] transition-all duration-200">
      <textarea
        ref={textareaRef}
        rows={1}
        placeholder="Ask about expenses, budgets, or forecasts..."
        className="w-full bg-transparent border-none focus:ring-0 text-[#1a1a1a] placeholder-[#8a8987] px-5 py-5 resize-none min-h-[64px] max-h-[300px] text-[16px] leading-relaxed"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={handleKeyDown}
        disabled={isLoading}
>>>>>>> 7d26faf (Updated)
      />
      
      <div className="flex items-center justify-between px-4 pb-4">
        <div className="flex items-center gap-1">
<<<<<<< HEAD
          <button className="flex items-center gap-2 px-3.5 py-2 text-[#8a8987] hover:text-[#ececec] bg-[#333230]/50 hover:bg-[#333230] border border-[#4a4947]/30 rounded-[10px] transition-all text-[13px] font-semibold">
=======
          <button className="flex items-center gap-2 px-3.5 py-2 text-[#555555] hover:text-[#cc0000] bg-[#f5f5f4] hover:bg-[#fff1f1] border border-[#e5e5e5] hover:border-[#ffcccc] rounded-[12px] transition-all text-[13px] font-bold">
>>>>>>> 7d26faf (Updated)
            <Paperclip className="w-4 h-4" />
            <span>Add files</span>
          </button>
        </div>
        
        <div className="flex items-center">
          <button 
            onClick={onSend}
<<<<<<< HEAD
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
=======
            disabled={!value.trim() || isLoading}
            className={cn(
              "p-3 rounded-[14px] transition-all shadow-[0_4px_12px_rgba(204,0,0,0.15)] flex items-center justify-center",
              value.trim() && !isLoading
                ? "bg-[#cc0000] text-white hover:bg-[#b30000] hover:scale-105" 
                : "bg-[#f5f5f4] text-[#8a8987] cursor-not-allowed shadow-none"
            )}
          >
            {isLoading ? (
              <RefreshCw className="w-5 h-5 animate-spin" />
            ) : (
              <ArrowRight className="w-5 h-5 stroke-[2.5px]" />
            )}
>>>>>>> 7d26faf (Updated)
          </button>
        </div>
      </div>
    </div>
  );
}
