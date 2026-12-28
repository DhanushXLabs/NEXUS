import React, { useState, useEffect, useRef } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend,
} from 'recharts';
import {
  Sparkles,
  ShieldCheck,
  Users,
  Ban,
  BarChart3,
  ScrollText,
  CheckCircle2,
  Bug,
  BookOpen,
  Code2,
  FileText,
  LayoutDashboard,
  User,
  UploadCloud,
  FolderOpen,
  LogOut,
  Bell,
  Search,
  ArrowRight,
  RefreshCw,
  Download,
  Check,
  ChevronRight,
  Copy,
  Terminal,
  Menu,
  X,
  Clock,
  Settings,
  AlertTriangle,
  Zap,
  Award,
  Layers,
  ChevronDown,
  Sun,
  Moon,
  Activity,
  KeyRound,
  FileCheck2,
  HelpCircle,
  Eye,
  EyeOff
} from 'lucide-react';
import api, { errMsg } from './api';
import { useAuth } from './auth';
import { useTheme } from './theme';

export default function NexusApp() {
  const location = useLocation();
  const { user, booting, logout, updateUser } = useAuth();
  const { dark } = useTheme();
  const [activeTab, setActiveTab] = useState(
    new URLSearchParams(window.location.search).get('tab') || (user ? 'dashboard' : 'auth')
  );
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [sharedAnalysis, setSharedAnalysis] = useState(null);
  const [sharedContent, setSharedContent] = useState('');
  const [handoffContent, setHandoffContent] = useState('');
  const [currentUser, setCurrentUser] = useState({
    name: user?.name || 'User',
    email: user?.email || '',
    role: user?.role === 'admin' ? 'Administrator' : 'User'
  });

  useEffect(() => {
    if (user) {
      setCurrentUser({
        name: user.name,
        email: user.email,
        role: user.role === 'admin' ? 'Administrator' : 'User'
      });
      setActiveTab((tab) =>
        tab === 'landing' || tab === 'auth' ? 'dashboard' : tab
      );
    } else if (!booting) {
      setCurrentUser({
        name: 'User',
        email: '',
        role: 'User'
      });
      // Logout or expired session always returns to the sign-in screen
      // (preserve the public landing page if that was requested explicitly).
      setActiveTab((tab) => (tab === 'landing' ? 'landing' : 'auth'));
    }
  }, [user, booting]);

  // Keep the free-tier backend warm while the app is open.
  useEffect(() => {
    const id = setInterval(() => {
      api.get('/api/health').catch(() => {});
    }, 5 * 60 * 1000);
    return () => clearInterval(id);
  }, []);

  const isDashboardView = Boolean(user) && !['landing', 'auth'].includes(activeTab);

  const DEVELOPER_EMAIL = 'dhanushmark3000@gmail.com';

  const handleNavigate = (tab) => {
    const protectedTabs = ['dashboard', 'text-analysis', 'code-analysis', 'rewriter', 'verification', 'bug-finder', 'admin', 'profile', 'pdf-upload'];
    if (!user && protectedTabs.includes(tab)) {
      setActiveTab('auth');
      return;
    }
    // Admin panel is exclusively for the developer account
    if (tab === 'admin' && user?.email !== DEVELOPER_EMAIL) {
      return;
    }
    setActiveTab(tab);
  };

  const reportMatch = location.pathname.match(/^\/report\/([^/]+)\/?$/);
  if (reportMatch) {
    return <ReportView analysisId={decodeURIComponent(reportMatch[1])} />;
  }

  if (booting) {
    return (
      <div className="min-h-screen bg-slate-50 dark:bg-[#070a13] flex flex-col items-center justify-center p-6 text-slate-800 dark:text-white transition-colors duration-300">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 1.5, repeat: Infinity, ease: 'linear' }}
          className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-indigo-500 to-purple-600 flex items-center justify-center shadow-lg shadow-indigo-500/30"
        >
          <Sparkles className="w-6 h-6 text-white" />
        </motion.div>
        <p className="mt-4 text-xs font-semibold text-slate-600 dark:text-slate-400 tracking-wider uppercase animate-pulse">
          Starting Nexus...
        </p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#070a13] text-slate-800 dark:text-slate-100 flex flex-col font-sans transition-colors duration-300 selection:bg-indigo-500 selection:text-white overflow-x-hidden">

      {/* Screen 1: Landing Page (public) */}
      {activeTab === 'landing' && <LandingPage onNavigate={handleNavigate} />}

      {/* Screen 2: User Login / Signup / Forgot password */}
      {activeTab === 'auth' && (
        <AuthPage
          onNavigate={handleNavigate}
          currentUser={currentUser}
          setCurrentUser={setCurrentUser}
        />
      )}

      {/* Dashboard & Workspace Shell (Screens 3 to 11) */}
      {isDashboardView && (
        <div className="flex flex-1 min-h-screen bg-slate-50 dark:bg-[#070a13] transition-colors duration-300">
          <Sidebar
            activeTab={activeTab}
            setActiveTab={handleNavigate}
            sidebarOpen={sidebarOpen}
            setSidebarOpen={setSidebarOpen}
            currentUser={currentUser}
          />
          <main className="flex-1 flex flex-col min-w-0 overflow-y-auto">
            <AppHeader
              activeTab={activeTab}
              setSidebarOpen={setSidebarOpen}
              onNavigate={handleNavigate}
              currentUser={currentUser}
              isDeveloper={currentUser.email === DEVELOPER_EMAIL}
            />
            <div className="p-4 sm:p-6 lg:p-8 flex-1">
              <AnimatePresence mode="wait">
                <motion.div
                  key={activeTab}
                  initial={{ opacity: 0, y: 14 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -14 }}
                  transition={{ duration: 0.22, ease: 'easeOut' }}
                >
                  {activeTab === 'dashboard' && <DashboardModule onNavigate={handleNavigate} currentUser={currentUser} />}
                  {activeTab === 'text-analysis' && <TextAnalysisModule onNavigate={handleNavigate} setSharedAnalysis={setSharedAnalysis} setSharedContent={setSharedContent} handoffContent={handoffContent} setHandoffContent={setHandoffContent} />}
                  {activeTab === 'code-analysis' && <CodeAnalysisModule onNavigate={handleNavigate} setSharedAnalysis={setSharedAnalysis} setSharedContent={setSharedContent} handoffContent={handoffContent} setHandoffContent={setHandoffContent} />}
                  {activeTab === 'rewriter' && <KnowledgeRewriterModule onNavigate={handleNavigate} sharedAnalysis={sharedAnalysis} sharedContent={sharedContent} setSharedAnalysis={setSharedAnalysis} setSharedContent={setSharedContent} />}
                  {activeTab === 'verification' && <VerificationModule sharedAnalysis={sharedAnalysis} />}
                  {activeTab === 'bug-finder' && <BugFinderModule sharedAnalysis={sharedAnalysis} sharedContent={sharedContent} setSharedAnalysis={setSharedAnalysis} setSharedContent={setSharedContent} />}
                  {activeTab === 'admin' && <AdminModule />}
                  {activeTab === 'profile' && <ProfileModule currentUser={currentUser} setCurrentUser={setCurrentUser} updateUser={updateUser} />}
                  {activeTab === 'pdf-upload' && <HistoryWithUpload onNavigate={handleNavigate} setSharedAnalysis={setSharedAnalysis} setSharedContent={setSharedContent} />}
                </motion.div>
              </AnimatePresence>
            </div>
          </main>
        </div>
      )}
    </div>
  );
}

/* =====================================================================
   1. LANDING PAGE COMPONENT
   ===================================================================== */
function LandingPage({ onNavigate }) {
  const { dark, toggle } = useTheme();
  const [activeNav, setActiveNav] = useState('home');

  const featurePills = [
    { title: 'AI Detection', subtitle: 'Text & Code', icon: Search, color: 'text-indigo-500 dark:text-indigo-400' },
    { title: 'Smart Rewriter', subtitle: 'Make It Original', icon: RefreshCw, color: 'text-purple-500 dark:text-purple-400' },
    { title: 'Bug Finder', subtitle: 'Find & Fix Issues', icon: Bug, color: 'text-amber-500 dark:text-amber-400' },
    { title: 'Verification', subtitle: 'Test Your Skills', icon: CheckCircle2, color: 'text-emerald-500 dark:text-emerald-400' },
    { title: 'Admin Panel', subtitle: 'Manage & Monitor', icon: ShieldCheck, color: 'text-cyan-500 dark:text-cyan-400' },
  ];

  return (
    <div className={`flex-1 flex flex-col ${dark ? 'bg-[#070a13] text-white' : 'bg-slate-50 text-slate-900'} overflow-hidden relative transition-colors duration-300 min-h-screen`}>
      {/* Background ambient neon glow effects */}
      <div className="absolute top-1/4 left-1/4 -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-indigo-500/15 rounded-full blur-[120px] pointer-events-none" />
      <div className="absolute top-1/3 right-1/4 translate-x-1/2 w-[30rem] h-[30rem] bg-purple-500/15 rounded-full blur-[140px] pointer-events-none" />

      {/* Main Navbar with Bordered Tabs */}
      <nav className={`max-w-7xl mx-auto w-full px-4 sm:px-6 py-4 flex items-center justify-between gap-2 relative z-10 border-b ${dark ? 'border-slate-800/80 bg-[#0a0f1d]/50' : 'border-slate-200/80 bg-white/70'} backdrop-blur-md sticky top-0 transition-colors duration-300`}>
        <div className="flex items-center gap-2 cursor-pointer" onClick={() => onNavigate('landing')}>
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-indigo-600 via-purple-600 to-pink-500 flex items-center justify-center shadow-lg shadow-indigo-500/25">
            <Sparkles className="w-5 h-5 text-white" />
          </div>
          <span className={`text-xl font-extrabold tracking-tight ${dark ? 'text-white' : 'text-slate-900'} flex items-center`}>
            Nexus<span className="text-purple-500 font-black">.</span>
          </span>
        </div>

        {/* Bordered Nav Tabs */}
        <div className={`hidden md:inline-flex items-center gap-1.5 p-1 rounded-xl border ${dark ? 'border-slate-800 bg-slate-900/60' : 'border-slate-200 bg-slate-100/80'} shadow-sm`}>
          {[
            { id: 'home', label: 'Home' },
            { id: 'features', label: 'Features' },
            { id: 'modules', label: 'Modules' },
            { id: 'pricing', label: 'Pricing' },
            { id: 'about', label: 'About' }
          ].map((tab) => (
            <motion.button
              key={tab.id}
              whileTap={{ scale: 0.96 }}
              onClick={() => {
                setActiveNav(tab.id);
                if (tab.id === 'about') onNavigate('profile');
                else if (tab.id !== 'home') onNavigate('dashboard');
              }}
              className={`px-3.5 py-1.5 rounded-lg text-xs font-semibold border transition-all ${
                activeNav === tab.id
                  ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-sm'
                  : dark
                  ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
                  : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
              }`}
            >
              {tab.label}
            </motion.button>
          ))}
        </div>

        <div className="flex items-center gap-2 sm:gap-3.5 shrink-0">
          {/* Day/Night Toggle Switch */}
          <motion.button
            onClick={toggle}
            whileTap={{ scale: 0.92 }}
            title={dark ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
            className={`relative w-16 h-8 rounded-full p-1 flex items-center justify-between border cursor-pointer transition-colors duration-300 ${
              dark
                ? 'bg-slate-900 border-slate-700 shadow-inner'
                : 'bg-indigo-50/90 border-indigo-200 shadow-inner'
            }`}
          >
            <Sun size={14} className={`z-10 transition-colors ${dark ? 'text-slate-500' : 'text-amber-500'}`} />
            <Moon size={14} className={`z-10 transition-colors ${dark ? 'text-indigo-400' : 'text-slate-400'}`} />
            <motion.div
              className={`absolute w-6 h-6 rounded-full shadow-md flex items-center justify-center ${
                dark
                  ? 'bg-gradient-to-tr from-indigo-500 to-purple-600'
                  : 'bg-white border border-amber-300 shadow-amber-200/50'
              }`}
              animate={{ x: dark ? 32 : 0 }}
              transition={{ type: 'spring', stiffness: 500, damping: 30 }}
            >
              {dark ? (
                <Moon size={11} className="text-white" />
              ) : (
                <Sun size={11} className="text-amber-500" />
              )}
            </motion.div>
          </motion.button>

          <button
            onClick={() => onNavigate('auth')}
            className={`hidden sm:inline-block whitespace-nowrap text-xs font-bold px-3.5 py-2 rounded-xl border ${dark ? 'border-slate-800 text-slate-300 hover:border-slate-700 hover:text-white' : 'border-slate-200 text-slate-700 hover:border-slate-300 hover:text-slate-900'} transition`}
          >
            Sign In
          </button>
          <motion.button
            whileHover={{ scale: 1.03 }}
            whileTap={{ scale: 0.97 }}
            onClick={() => onNavigate('auth')}
            className="px-3 sm:px-4 py-2 rounded-xl bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-500 text-white font-bold text-xs shadow-lg shadow-indigo-500/25 border border-indigo-400/40 hover:shadow-indigo-500/40 transition-all flex items-center gap-1.5 whitespace-nowrap"
          >
            Get Started
            <ArrowRight className="w-3.5 h-3.5" />
          </motion.button>
        </div>
      </nav>

      {/* Hero Section */}
      <div className="max-w-7xl mx-auto w-full px-6 pt-12 pb-16 flex-1 grid lg:grid-cols-12 gap-12 items-center relative z-10">
        <div className="lg:col-span-7 space-y-6">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-indigo-500/10 border border-indigo-500/30 text-xs font-bold text-indigo-600 dark:text-indigo-400">
            <span className="w-2 h-2 rounded-full bg-cyan-400 animate-pulse" />
            Next-Gen AI Learning & Verification Platform
          </div>

          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-black tracking-tight leading-[1.15]">
            <span className={dark ? 'text-white' : 'text-slate-900'}>Analyze</span> <span className="text-indigo-500">•</span>{' '}
            <span className="text-purple-500">Rewrite</span> <span className="text-indigo-500">•</span>{' '}
            <span className="text-pink-500">Build</span> <br />
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500">
              Smarter with AI
            </span>
          </h1>

          <p className={`text-base sm:text-lg ${dark ? 'text-slate-400' : 'text-slate-600'} max-w-xl leading-relaxed font-medium`}>
            Nexus provides combined textual and source-code analysis, intelligent re-writing, automated knowledge verification, and full administration.
          </p>

          <div className="flex flex-wrap items-center gap-4 pt-4">
            <motion.button
              whileHover={{ scale: 1.04 }}
              whileTap={{ scale: 0.96 }}
              onClick={() => onNavigate('auth')}
              className="px-7 py-3.5 rounded-xl bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-500 text-white font-bold text-sm shadow-xl shadow-indigo-500/30 hover:shadow-indigo-500/50 border border-indigo-400/50 transition-all flex items-center gap-2"
            >
              Get Started Free <ArrowRight className="w-4 h-4" />
            </motion.button>
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={() => onNavigate('dashboard')}
              className={`px-6 py-3.5 rounded-xl border ${dark ? 'bg-slate-900/80 hover:bg-slate-800 border-slate-700/80 text-slate-200' : 'bg-white hover:bg-slate-50 border-slate-300 text-slate-800 shadow-sm'} font-bold text-sm transition flex items-center gap-2`}
            >
              Explore Dashboard
            </motion.button>
          </div>
        </div>

        {/* 3D Isometric Cyber Mockup */}
        <div className="lg:col-span-5 flex justify-center items-center relative">
          <motion.div
            animate={{ y: [-6, 6, -6] }}
            transition={{ duration: 4.5, repeat: Infinity, ease: 'easeInOut' }}
            className="w-full max-w-md relative"
          >
            <div className={`relative mx-auto rounded-2xl p-1 border shadow-2xl backdrop-blur-xl ${dark ? 'bg-gradient-to-br from-indigo-500/20 via-purple-500/20 to-pink-500/10 border-indigo-500/30 shadow-indigo-500/20' : 'bg-gradient-to-br from-indigo-100 via-purple-100 to-pink-100 border-indigo-300/60 shadow-indigo-200/50'}`}>
              <div className={`rounded-xl p-5 border space-y-4 ${dark ? 'bg-[#0b101e] border-slate-800' : 'bg-white border-slate-200 shadow-inner'}`}>
                <div className={`flex items-center justify-between border-b pb-3 ${dark ? 'border-slate-800/80' : 'border-slate-200'}`}>
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full bg-red-500" />
                    <div className="w-3 h-3 rounded-full bg-yellow-500" />
                    <div className="w-3 h-3 rounded-full bg-green-500" />
                  </div>
                  <span className="text-[11px] font-mono text-indigo-500 dark:text-indigo-400 flex items-center gap-1 font-semibold">
                    <Terminal className="w-3.5 h-3.5" /> nexus-engine.v1
                  </span>
                </div>

                <div className="space-y-2.5 font-mono text-xs">
                  <div className={`${dark ? 'text-slate-400' : 'text-slate-600'} flex items-center gap-2`}>
                    <span className="text-emerald-500 font-bold">✔</span> Initializing Dual-Engine Analyzer...
                  </div>
                  <div className={`${dark ? 'text-slate-400' : 'text-slate-600'} flex items-center gap-2`}>
                    <span className="text-indigo-500 font-bold">⚡</span> Scanning AST & Linguistic metrics...
                  </div>
                  <div className={`p-3.5 rounded-xl border ${dark ? 'bg-indigo-950/40 border-indigo-500/30 text-indigo-200' : 'bg-indigo-50/80 border-indigo-200 text-indigo-900'}`}>
                    <p className="text-xs">Originality Score: <span className="font-extrabold text-emerald-500">94%</span></p>
                    <p className={`text-[11px] ${dark ? 'text-slate-400' : 'text-slate-600'} mt-1`}>Status: Human-authored syntax with high readability</p>
                  </div>
                </div>

                <div className="flex justify-between items-center pt-2">
                  <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Engine Verification</span>
                  <span className="px-2.5 py-1 rounded-md bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 text-[10px] font-bold border border-emerald-500/30">Active</span>
                </div>
              </div>
            </div>
          </motion.div>
        </div>
      </div>

      {/* Feature Cards with Borders */}
      <div className="max-w-7xl mx-auto w-full px-6 pb-12 relative z-10">
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3.5">
          {featurePills.map((p, i) => {
            const Icon = p.icon;
            return (
              <motion.div
                key={i}
                whileHover={{ y: -4, scale: 1.02 }}
                onClick={() => onNavigate('dashboard')}
                className={`p-4 rounded-xl border cursor-pointer transition-all flex items-center gap-3.5 ${
                  dark
                    ? 'bg-slate-900/60 border-slate-800/90 hover:border-indigo-500/50 shadow-none'
                    : 'bg-white border-slate-200 hover:border-indigo-400 shadow-sm'
                }`}
              >
                <div className={`p-2.5 rounded-lg border ${dark ? 'bg-slate-800/80 border-slate-700/60' : 'bg-slate-100 border-slate-200'} ${p.color}`}>
                  <Icon className="w-5 h-5" />
                </div>
                <div>
                  <h4 className={`text-xs font-bold ${dark ? 'text-white' : 'text-slate-900'}`}>{p.title}</h4>
                  <p className={`text-[11px] ${dark ? 'text-slate-400' : 'text-slate-500'}`}>{p.subtitle}</p>
                </div>
              </motion.div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

/* =====================================================================
   2. AUTH (LOGIN / SIGNUP) COMPONENT
   ===================================================================== */
function PasswordField({
  value,
  onChange,
  placeholder,
  autoComplete = 'new-password',
  required = true,
  minLength,
  compact = false,
}) {
  const { dark } = useTheme();
  const [visible, setVisible] = useState(false);

  return (
    <div className="relative">
      <input
        type={visible ? 'text' : 'password'}
        required={required}
        minLength={minLength}
        autoComplete={autoComplete}
        placeholder={placeholder}
        value={value}
        onChange={onChange}
        className={`w-full px-3.5 py-2.5 pr-11 rounded-xl border transition focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 ${
          compact ? 'text-xs' : 'text-sm'
        } ${
          dark
            ? 'bg-[#0b101e] border-slate-800 text-slate-100 placeholder:text-slate-500'
            : 'bg-slate-50 border-slate-200 text-slate-900 placeholder:text-slate-400'
        }`}
      />
      <button
        type="button"
        onClick={() => setVisible((v) => !v)}
        aria-label={visible ? 'Hide password' : 'Show password'}
        title={visible ? 'Hide password' : 'Show password'}
        className={`absolute inset-y-0 right-0 px-3 flex items-center justify-center rounded-r-xl transition ${
          dark ? 'text-slate-400 hover:text-indigo-400' : 'text-slate-500 hover:text-indigo-600'
        }`}
      >
        {visible ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
      </button>
    </div>
  );
}

function AuthPage({ onNavigate, currentUser, setCurrentUser }) {
  const { dark, toggle } = useTheme();
  const { login, register } = useAuth();
  const [isLogin, setIsLogin] = useState(true);
  const [view, setView] = useState('login'); // 'login' | 'signup' | 'forgot'
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const t = setTimeout(() => setReady(true), 50);
    return () => clearTimeout(t);
  }, []);

  const switchView = (next) => {
    setView(next);
    setIsLogin(next !== 'signup');
    setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      if (isLogin) {
        const u = await login(email.trim(), password);
        setCurrentUser({ ...currentUser, name: u.name, email: u.email });
      } else {
        await register(name.trim(), email.trim(), password);
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        setIsLogin(true);
        setError('');
        return;
      }
      onNavigate('dashboard');
    } catch (err) {
      setError(errMsg(err, 'Authentication error. Is the backend running?'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={`flex-1 flex items-center justify-center p-4 sm:p-6 relative overflow-hidden transition-colors duration-300 min-h-screen ${dark ? 'bg-[#070a13]' : 'bg-slate-100'}`}>
      {/* Day/Night Toggle Switch */}
      <motion.button
        onClick={toggle}
        whileTap={{ scale: 0.92 }}
        title={dark ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
        className={`absolute top-5 right-5 z-50 w-16 h-8 rounded-full p-1 flex items-center justify-between border cursor-pointer transition-colors duration-300 ${
          dark
            ? 'bg-slate-900 border-slate-700 shadow-inner'
            : 'bg-white border-slate-300 shadow-md'
        }`}
      >
        <Sun size={14} className={`z-10 transition-colors ${dark ? 'text-slate-500' : 'text-amber-500'}`} />
        <Moon size={14} className={`z-10 transition-colors ${dark ? 'text-indigo-400' : 'text-slate-400'}`} />
        <motion.div
          className={`absolute w-6 h-6 rounded-full shadow-md flex items-center justify-center ${
            dark
              ? 'bg-gradient-to-tr from-indigo-500 to-purple-600'
              : 'bg-white border border-amber-300 shadow-amber-200/50'
          }`}
          animate={{ x: dark ? 32 : 0 }}
          transition={{ type: 'spring', stiffness: 500, damping: 30 }}
        >
          {dark ? (
            <Moon size={11} className="text-white" />
          ) : (
            <Sun size={11} className="text-amber-500" />
          )}
        </motion.div>
      </motion.button>

      {view === 'forgot' ? (
        <ForgotPasswordPanel
          initialEmail={email}
          onBack={() => switchView('login')}
        />
      ) : (
        <div className={`w-full max-w-4xl rounded-2xl overflow-hidden shadow-2xl border grid md:grid-cols-12 md:min-h-[580px] transition-all duration-300 ${
          dark ? 'border-slate-800 bg-[#0d1424]' : 'border-slate-200 bg-white'
        }`}>
          {/* Left Side: Brand Panel */}
          <div className="md:col-span-5 bg-gradient-to-br from-[#161233] via-[#1d143d] to-[#2c154f] p-5 sm:p-8 flex flex-col justify-between relative overflow-hidden text-white border-r border-indigo-500/20">
            <div className="absolute inset-0 bg-[radial-gradient(circle_at_30%_30%,rgba(139,92,246,0.25),transparent_60%)]" />

            <div className="relative z-10 space-y-2 sm:space-y-6">
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-indigo-500 to-pink-500 flex items-center justify-center shadow-lg shadow-indigo-500/30">
                  <Sparkles className="w-4 h-4 text-white" />
                </div>
                <span className="text-xl font-extrabold tracking-tight">Nexus</span>
              </div>

              <div className="pt-1 sm:pt-4">
                <h2 className="text-xl sm:text-2xl font-extrabold leading-tight">
                  AI Content & Code Analyzer
                </h2>
                <p className="text-[11px] sm:text-xs text-slate-300 mt-2 leading-relaxed font-medium">
                  Verify understanding, transform code, and ensure quality in one integrated platform.
                </p>
              </div>

              <div className="hidden sm:flex py-6 justify-center">
                <div className="w-28 h-28 rounded-full bg-gradient-to-r from-indigo-500/30 to-pink-500/30 blur-xl absolute" />
                <div className="relative w-24 h-24 rounded-2xl bg-gradient-to-tr from-indigo-600 to-purple-500 p-0.5 shadow-xl rotate-12 flex items-center justify-center border border-indigo-400/40">
                  <div className="w-full h-full bg-[#110e26] rounded-2xl flex items-center justify-center">
                    <Zap className="w-10 h-10 text-cyan-400 -rotate-12" />
                  </div>
                </div>
              </div>
            </div>

            <div className="hidden sm:block relative z-10 space-y-2 text-xs text-slate-200">
              <div className="flex items-center gap-2">
                <Check className="w-3.5 h-3.5 text-cyan-400" />
                <span>Text & Source Code Analysis</span>
              </div>
              <div className="flex items-center gap-2">
                <Check className="w-3.5 h-3.5 text-cyan-400" />
                <span>AI Likelihood Estimation</span>
              </div>
              <div className="flex items-center gap-2">
                <Check className="w-3.5 h-3.5 text-cyan-400" />
                <span>Knowledge Verification Engine</span>
              </div>
              <div className="flex items-center gap-2">
                <Check className="w-3.5 h-3.5 text-cyan-400" />
                <span>Enterprise Grade Security</span>
              </div>
            </div>
          </div>

          {/* Right Side: Auth Card with Dedicated Bordered Tabs */}
          <div className={`md:col-span-7 p-6 sm:p-10 flex flex-col justify-center transition-colors duration-300 ${
            dark ? 'bg-[#0d1424] text-slate-100' : 'bg-white text-slate-900'
          }`}>
            {/* Bordered Segmented Tab Switcher */}
            <div className={`flex p-1.5 rounded-xl border mb-6 relative shadow-inner ${
              dark ? 'border-slate-800 bg-slate-950/70' : 'border-slate-200 bg-slate-100/90'
            }`}>
              <motion.button
                type="button"
                whileTap={{ scale: 0.97 }}
                onClick={() => switchView('login')}
                className={`flex-1 py-2 text-xs font-bold rounded-lg border transition-all duration-200 flex items-center justify-center gap-2 ${
                  isLogin
                    ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
                    : dark
                    ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-800'
                    : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-200'
                }`}
              >
                <User className="w-3.5 h-3.5" />
                <span>Sign In</span>
              </motion.button>
              <motion.button
                type="button"
                whileTap={{ scale: 0.97 }}
                onClick={() => switchView('signup')}
                className={`flex-1 py-2 text-xs font-bold rounded-lg border transition-all duration-200 flex items-center justify-center gap-2 ${
                  !isLogin
                    ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
                    : dark
                    ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-800'
                    : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-200'
                }`}
              >
                <Sparkles className="w-3.5 h-3.5" />
                <span>Create Account</span>
              </motion.button>
            </div>

            <div>
              <h3 className={`text-xl font-extrabold ${dark ? 'text-white' : 'text-slate-900'}`}>
                {isLogin ? 'Welcome Back! 👋' : 'Create an Account 🚀'}
              </h3>
              <p className={`text-xs ${dark ? 'text-slate-400' : 'text-slate-500'} mt-1 mb-6`}>
                {isLogin ? 'Sign in to access your analysis dashboard' : 'Join Nexus to analyze, rewrite, and verify code'}
              </p>
            </div>

            {error && (
              <div className="p-3 mb-4 rounded-xl bg-red-500/10 text-red-500 text-xs border border-red-500/30 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4" autoComplete="off">
              <input type="text" autoComplete="username" style={{ display: 'none' }} aria-hidden="true" readOnly tabIndex={-1} />
              <input type="password" autoComplete="current-password" style={{ display: 'none' }} aria-hidden="true" readOnly tabIndex={-1} />

              {ready && !isLogin && (
                <div>
                  <label className={`block text-xs font-bold mb-1 ${dark ? 'text-slate-300' : 'text-slate-700'}`}>Full Name</label>
                  <input
                    type="text"
                    required
                    autoComplete="new-password"
                    placeholder="e.g. Dhanush S"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    className={`w-full px-3.5 py-2.5 rounded-xl border text-sm transition focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 ${
                      dark
                        ? 'bg-[#0b101e] border-slate-800 text-slate-100 placeholder:text-slate-500'
                        : 'bg-slate-50 border-slate-200 text-slate-900 placeholder:text-slate-400'
                    }`}
                  />
                </div>
              )}

              {ready && (
                <div>
                  <label className={`block text-xs font-bold mb-1 ${dark ? 'text-slate-300' : 'text-slate-700'}`}>Email</label>
                  <input
                    type="text"
                    required
                    autoComplete="new-password"
                    placeholder="Enter your email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className={`w-full px-3.5 py-2.5 rounded-xl border text-sm transition focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 ${
                      dark
                        ? 'bg-[#0b101e] border-slate-800 text-slate-100 placeholder:text-slate-500'
                        : 'bg-slate-50 border-slate-200 text-slate-900 placeholder:text-slate-400'
                    }`}
                  />
                </div>
              )}

              {ready && (
                <div>
                  <div className="flex justify-between items-center mb-1">
                    <label className={`text-xs font-bold ${dark ? 'text-slate-300' : 'text-slate-700'}`}>Password</label>
                    {isLogin && (
                      <button
                        type="button"
                        onClick={() => switchView('forgot')}
                        className="text-xs text-indigo-500 hover:text-indigo-400 font-semibold transition hover:underline"
                      >
                        Forgot password?
                      </button>
                    )}
                  </div>
                  <PasswordField
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Strong password"
                    autoComplete={isLogin ? 'current-password' : 'new-password'}
                  />
                </div>
              )}

              <motion.button
                whileHover={{ scale: 1.01 }}
                whileTap={{ scale: 0.98 }}
                type="submit"
                disabled={loading}
                className="w-full py-3 rounded-xl bg-gradient-to-r from-indigo-600 via-purple-600 to-indigo-700 text-white font-bold text-sm shadow-lg shadow-indigo-600/25 hover:shadow-indigo-600/40 border border-indigo-400/40 transition disabled:opacity-50"
              >
                {loading ? 'Processing...' : isLogin ? 'Sign In to Nexus' : 'Create Your Account'}
              </motion.button>
            </form>

            <p className={`text-center text-xs mt-6 ${dark ? 'text-slate-400' : 'text-slate-500'}`}>
              {isLogin ? "Don't have an account? " : 'Already registered? '}
              <button
                onClick={() => switchView(isLogin ? 'signup' : 'login')}
                className="text-indigo-500 font-bold hover:underline"
              >
                {isLogin ? 'Sign up' : 'Sign in'}
              </button>
            </p>
          </div>
        </div>
      )}
    </div>
  );
}

/* =====================================================================
   2b. FORGOT PASSWORD (EMAIL OTP -> NEW PASSWORD)
   ===================================================================== */
function ForgotPasswordPanel({ initialEmail = '', onBack }) {
  const { dark } = useTheme();
  const [step, setStep] = useState('email'); // 'email' | 'otp' | 'reset' | 'done'
  const [email, setEmail] = useState(initialEmail);
  const [otp, setOtp] = useState('');
  const [resetToken, setResetToken] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [onScreenOtp, setOnScreenOtp] = useState('');

  const requestOtp = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    setOnScreenOtp('');
    setLoading(true);
    try {
      const { data } = await api.post('/api/auth/forgot-password', {
        email: email.trim(),
      });
      if (data.otp) {
        setOnScreenOtp(data.otp);
        setOtp(data.otp);
        setMessage('');
      } else {
        setMessage(data.message || 'If an account exists, a reset code was sent.');
      }
      setStep('otp');
    } catch (err) {
      setError(errMsg(err, 'Could not send the reset code.'));
    } finally {
      setLoading(false);
    }
  };

  const submitOtp = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    setLoading(true);
    try {
      const { data } = await api.post('/api/auth/verify-otp', {
        email: email.trim(),
        otp: otp.trim(),
      });
      setResetToken(data.reset_token);
      setStep('reset');
    } catch (err) {
      setError(errMsg(err, 'Invalid or expired code.'));
    } finally {
      setLoading(false);
    }
  };

  const submitReset = async (e) => {
    e.preventDefault();
    setError('');
    if (newPassword.length < 8) {
      setError('Password must be at least 8 characters.');
      return;
    }
    if (newPassword !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }
    setLoading(true);
    try {
      await api.post('/api/auth/reset-password', {
        reset_token: resetToken,
        new_password: newPassword,
      });
      setStep('done');
    } catch (err) {
      setError(errMsg(err, 'Could not reset the password.'));
    } finally {
      setLoading(false);
    }
  };

  const inputClass = `w-full px-3.5 py-2.5 rounded-xl border text-sm transition focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 ${
    dark ? 'bg-[#0b101e] border-slate-800 text-slate-100 placeholder:text-slate-500' : 'bg-slate-50 border-slate-200 text-slate-900 placeholder:text-slate-400'
  }`;

  return (
    <div className={`w-full max-w-md rounded-2xl overflow-hidden shadow-2xl border p-8 sm:p-10 transition-colors duration-300 ${
      dark ? 'border-slate-800 bg-[#0d1424] text-slate-100' : 'border-slate-200 bg-white text-slate-900'
    }`}>
      <div className="flex items-center gap-3 mb-6">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-600 to-pink-500 flex items-center justify-center shadow-lg shadow-indigo-500/25">
          <ShieldCheck className="w-5 h-5 text-white" />
        </div>
        <div>
          <h3 className={`text-lg font-extrabold leading-tight ${dark ? 'text-white' : 'text-slate-900'}`}>Reset your password</h3>
          <p className={`text-[11px] ${dark ? 'text-slate-400' : 'text-slate-500'}`}>Nexus account recovery</p>
        </div>
      </div>

      {error && (
        <div className="p-3 mb-4 rounded-xl bg-red-500/10 text-red-500 text-xs border border-red-500/30">
          {error}
        </div>
      )}
      {message && step !== 'done' && (
        <div className="p-3 mb-4 rounded-xl bg-indigo-500/10 text-indigo-500 text-xs border border-indigo-500/30">
          {message}
        </div>
      )}

      {step === 'email' && (
        <form onSubmit={requestOtp} className="space-y-4">
          <div>
            <label className={`block text-xs font-bold mb-1 ${dark ? 'text-slate-300' : 'text-slate-700'}`}>
              Account email
            </label>
            <input
              type="email"
              required
              autoComplete="email"
              placeholder="you@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className={inputClass}
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 rounded-xl bg-gradient-to-r from-indigo-600 via-purple-600 to-indigo-700 text-white font-bold text-sm shadow-lg shadow-indigo-600/25 border border-indigo-400/40 disabled:opacity-60 transition"
          >
            {loading ? 'Sending code...' : 'Send reset code'}
          </button>
          <p className={`text-[11px] ${dark ? 'text-slate-400' : 'text-slate-500'} leading-relaxed`}>
            A 6-digit code will be emailed to you. If email delivery is unavailable, the code is shown on screen instead. It expires in 10 minutes.
          </p>
        </form>
      )}

      {step === 'otp' && (
        <form onSubmit={submitOtp} className="space-y-4">
          {onScreenOtp && (
            <div className={`p-4 rounded-xl border text-center space-y-1 ${
              dark ? 'bg-amber-500/10 border-amber-500/30' : 'bg-amber-50 border-amber-300'
            }`}>
              <p className={`text-[11px] font-semibold ${dark ? 'text-amber-300' : 'text-amber-800'}`}>
                Email delivery is unavailable — use this verification code:
              </p>
              <p className={`text-2xl font-black tracking-[0.35em] font-mono ${dark ? 'text-white' : 'text-slate-900'}`}>
                {onScreenOtp}
              </p>
              <p className="text-[10px] text-slate-500">Already filled in below. It expires in 10 minutes.</p>
            </div>
          )}
          <div>
            <label className={`block text-xs font-bold mb-1 ${dark ? 'text-slate-300' : 'text-slate-700'}`}>
              Verification code
            </label>
            <input
              type="text"
              required
              inputMode="numeric"
              autoComplete="one-time-code"
              maxLength={12}
              placeholder="6-digit code"
              value={otp}
              onChange={(e) => setOtp(e.target.value)}
              className={`${inputClass} tracking-[0.4em] text-center font-mono text-base`}
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 rounded-xl bg-gradient-to-r from-indigo-600 via-purple-600 to-indigo-700 text-white font-bold text-sm shadow-lg shadow-indigo-600/25 border border-indigo-400/40 disabled:opacity-60 transition"
          >
            {loading ? 'Verifying...' : 'Verify code'}
          </button>
          <button
            type="button"
            onClick={() => { setStep('email'); setMessage(''); setError(''); setOtp(''); setOnScreenOtp(''); }}
            className={`w-full text-xs font-semibold ${dark ? 'text-slate-400 hover:text-white' : 'text-slate-500 hover:text-slate-800'}`}
          >
            Use a different email
          </button>
        </form>
      )}

      {step === 'reset' && (
        <form onSubmit={submitReset} className="space-y-4">
          <div>
            <label className={`block text-xs font-bold mb-1 ${dark ? 'text-slate-300' : 'text-slate-700'}`}>
              New password
            </label>
            <PasswordField
              minLength={8}
              placeholder="At least 8 characters"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
            />
          </div>
          <div>
            <label className={`block text-xs font-bold mb-1 ${dark ? 'text-slate-300' : 'text-slate-700'}`}>
              Confirm new password
            </label>
            <PasswordField
              minLength={8}
              placeholder="Repeat the new password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 rounded-xl bg-gradient-to-r from-indigo-600 via-purple-600 to-indigo-700 text-white font-bold text-sm shadow-lg shadow-indigo-600/25 border border-indigo-400/40 disabled:opacity-60 transition"
          >
            {loading ? 'Saving...' : 'Set new password'}
          </button>
        </form>
      )}

      {step === 'done' && (
        <div className="space-y-4">
          <div className="p-3 rounded-xl bg-emerald-500/10 text-emerald-500 text-xs border border-emerald-500/30">
            Password reset successfully. You can now log in with your new password.
          </div>
          <button
            type="button"
            onClick={onBack}
            className="w-full py-3 rounded-xl bg-gradient-to-r from-indigo-600 via-purple-600 to-indigo-700 text-white font-bold text-sm shadow-lg shadow-indigo-600/25 border border-indigo-400/40 transition"
          >
            Back to login
          </button>
        </div>
      )}

      {step !== 'done' && (
        <button
          type="button"
          onClick={onBack}
          className={`mt-5 w-full text-center text-xs font-semibold ${dark ? 'text-slate-400 hover:text-white' : 'text-slate-500 hover:text-slate-800'}`}
        >
          Back to login
        </button>
      )}
    </div>
  );
}

/* =====================================================================
   SIDEBAR & APP HEADER COMPONENT
   ===================================================================== */
function Sidebar({ activeTab, setActiveTab, sidebarOpen, setSidebarOpen, currentUser }) {
  const { logout } = useAuth();
  const { dark } = useTheme();
  const DEVELOPER_EMAIL = 'dhanushmark3000@gmail.com';
  const isDeveloper = currentUser?.email === DEVELOPER_EMAIL;

  const menuItems = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'text-analysis', label: 'Text Analysis', icon: FileText },
    { id: 'code-analysis', label: 'Code Analysis', icon: Code2 },
    { id: 'rewriter', label: 'Knowledge Rewriter', icon: RefreshCw },
    { id: 'verification', label: 'Verification', icon: CheckCircle2 },
    { id: 'bug-finder', label: 'Bug Finder', icon: Bug },
    { id: 'pdf-upload', label: 'History / Upload', icon: UploadCloud },
    ...(isDeveloper ? [{ id: 'admin', label: 'Admin Panel', icon: ShieldCheck }] : []),
    { id: 'profile', label: 'Profile', icon: User },
  ];

  return (
    <>
      {sidebarOpen && (
        <div
          onClick={() => setSidebarOpen(false)}
          className="fixed inset-0 bg-black/60 z-30 lg:hidden backdrop-blur-sm"
        />
      )}

      <aside
        className={`fixed lg:static top-0 bottom-0 left-0 z-40 w-64 border-r flex flex-col justify-between transition-all duration-200 ease-in-out ${
          dark ? 'bg-[#0a0f1d] border-slate-800/80' : 'bg-white border-slate-200 shadow-sm'
        } ${sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}`}
      >
        <div className="p-5 space-y-6">
          {/* Brand Logo */}
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2.5 cursor-pointer" onClick={() => { setActiveTab('dashboard'); setSidebarOpen(false); }}>
              <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-indigo-500 to-purple-600 flex items-center justify-center shadow-lg shadow-indigo-500/20">
                <Sparkles className="w-4 h-4 text-white" />
              </div>
              <span className={`font-extrabold text-lg tracking-tight ${dark ? 'text-white' : 'text-slate-900'}`}>Nexus</span>
            </div>
            <button onClick={() => setSidebarOpen(false)} className={`lg:hidden ${dark ? 'text-slate-400 hover:text-white' : 'text-slate-500 hover:text-slate-800'}`}>
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* User Card with Border */}
          <div className={`p-3 rounded-xl border flex items-center gap-3 ${
            dark ? 'bg-slate-900/80 border-slate-800' : 'bg-slate-50 border-slate-200'
          }`}>
            <div className="w-9 h-9 rounded-full bg-gradient-to-tr from-indigo-500 to-pink-500 flex items-center justify-center text-xs font-bold text-white shadow-md">
              {currentUser.name.slice(0, 2).toUpperCase()}
            </div>
            <div className="min-w-0 flex-1">
              <h4 className={`text-xs font-bold truncate ${dark ? 'text-white' : 'text-slate-900'}`}>{currentUser.name}</h4>
              <p className={`text-[10px] truncate ${dark ? 'text-slate-400' : 'text-slate-500'}`}>{currentUser.role}</p>
            </div>
          </div>

          {/* Nav List with Dedicated Bordered Tabs */}
          <nav className="space-y-1.5 pt-2">
            {menuItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <motion.button
                  key={item.id}
                  whileHover={{ x: 3 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => {
                    setActiveTab(item.id);
                    setSidebarOpen(false);
                  }}
                  className={`w-full flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all border ${
                    isActive
                      ? 'bg-gradient-to-r from-indigo-600 to-purple-600 text-white border-indigo-400/50 shadow-md shadow-indigo-600/25'
                      : dark
                      ? 'border-transparent text-slate-400 hover:text-slate-100 hover:bg-slate-900/60 hover:border-slate-800'
                      : 'border-transparent text-slate-600 hover:text-slate-900 hover:bg-slate-100 hover:border-slate-200'
                  }`}
                >
                  <div className="flex items-center gap-3">
                    <Icon className={`w-4 h-4 ${isActive ? 'text-white' : dark ? 'text-slate-400' : 'text-slate-500'}`} />
                    <span>{item.label}</span>
                  </div>
                  {isActive && (
                    <motion.span
                      layoutId="sidebarActiveDot"
                      className="w-1.5 h-1.5 rounded-full bg-white shadow-sm"
                    />
                  )}
                </motion.button>
              );
            })}
          </nav>
        </div>

        {/* Sidebar Footer with Borders */}
        <div className={`p-5 border-t space-y-1 ${dark ? 'border-slate-800/80' : 'border-slate-200'}`}>
          <button
            onClick={() => { setActiveTab('profile'); setSidebarOpen(false); }}
            className={`w-full flex items-center gap-3 px-3.5 py-2 rounded-xl text-xs font-semibold transition border ${
              dark
                ? 'border-transparent text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 hover:border-slate-800'
                : 'border-transparent text-slate-600 hover:text-slate-900 hover:bg-slate-100 hover:border-slate-200'
            }`}
          >
            <Settings className="w-4 h-4" />
            <span>Settings</span>
          </button>
          <button
            onClick={async () => {
              await logout();
              setSidebarOpen(false);
            }}
            className="w-full flex items-center gap-3 px-3.5 py-2 rounded-xl text-xs font-semibold text-red-500 hover:bg-red-500/10 border border-transparent hover:border-red-500/20 transition"
          >
            <LogOut className="w-4 h-4" />
            <span>Logout</span>
          </button>
        </div>
      </aside>
    </>
  );
}

const SEARCHABLE_MODULES = [
  { id: 'dashboard', label: 'Dashboard', keywords: 'home overview', icon: LayoutDashboard },
  { id: 'text-analysis', label: 'Text Analysis', keywords: 'text ai detection content', icon: FileText },
  { id: 'code-analysis', label: 'Code Analysis', keywords: 'code ai detection', icon: Code2 },
  { id: 'rewriter', label: 'Knowledge Rewriter', keywords: 'rewrite transform', icon: RefreshCw },
  { id: 'verification', label: 'Verification', keywords: 'quiz questions test', icon: CheckCircle2 },
  { id: 'bug-finder', label: 'Bug Finder', keywords: 'bugs errors code', icon: Bug },
  { id: 'pdf-upload', label: 'History / Upload', keywords: 'history documents pdf upload records', icon: UploadCloud },
  { id: 'admin', label: 'Admin Panel', keywords: 'admin users', icon: ShieldCheck },
  { id: 'profile', label: 'Profile', keywords: 'settings account', icon: User },
];

function AppHeader({ activeTab, setSidebarOpen, onNavigate, currentUser, isDeveloper }) {
  const { dark, toggle } = useTheme();
  const [query, setQuery] = useState('');
  const [analyses, setAnalyses] = useState([]);
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(false);
  const [activeIndex, setActiveIndex] = useState(0);
  const searchRef = useRef(null);
  const bellRef = useRef(null);
  const [bellOpen, setBellOpen] = useState(false);
  const [recentItems, setRecentItems] = useState([]);
  const [recentLoading, setRecentLoading] = useState(false);
  const [hasUnread, setHasUnread] = useState(false);
  const lastSeenKey = `nexus_last_seen_analysis:${currentUser?.email || 'default'}`;

  const q = query.trim();
  const lowerQ = q.toLowerCase();
  const modules = q
    ? SEARCHABLE_MODULES.filter(
        (m) => (m.id !== 'admin' || isDeveloper) &&
          `${m.label} ${m.keywords}`.toLowerCase().includes(lowerQ)
      ).slice(0, 5)
    : [];

  useEffect(() => {
    if (!q) {
      setAnalyses([]);
      setLoading(false);
      return;
    }
    let cancelled = false;
    setAnalyses([]);
    setLoading(true);
    const timer = setTimeout(() => {
      api.get('/api/history', { params: { q, page_size: 6 } })
        .then(({ data }) => { if (!cancelled) setAnalyses(data.items || []); })
        .catch(() => { if (!cancelled) setAnalyses([]); })
        .finally(() => { if (!cancelled) setLoading(false); });
    }, 250);
    return () => { cancelled = true; clearTimeout(timer); };
  }, [q]);

  useEffect(() => { setActiveIndex(0); }, [q, analyses]);

  const loadRecent = (markRead = false) => {
    setRecentLoading(true);
    return api.get('/api/history', { params: { page_size: 5 } })
      .then(({ data }) => {
        const items = data.items || [];
        setRecentItems(items);
        const latestId = items[0]?.analysis_id || '';
        const lastSeen = localStorage.getItem(lastSeenKey);
        if (markRead || lastSeen === null) {
          localStorage.setItem(lastSeenKey, latestId);
          setHasUnread(false);
        } else {
          setHasUnread(Boolean(latestId && latestId !== lastSeen));
        }
      })
      .catch(() => setRecentItems([]))
      .finally(() => setRecentLoading(false));
  };

  useEffect(() => { loadRecent(); }, [lastSeenKey]);

  useEffect(() => {
    const onDocMouseDown = (e) => {
      if (searchRef.current && !searchRef.current.contains(e.target)) setOpen(false);
      if (bellRef.current && !bellRef.current.contains(e.target)) setBellOpen(false);
    };
    const onKeyDown = (e) => {
      if (e.key === 'Escape') setBellOpen(false);
    };
    document.addEventListener('mousedown', onDocMouseDown);
    document.addEventListener('keydown', onKeyDown);
    return () => {
      document.removeEventListener('mousedown', onDocMouseDown);
      document.removeEventListener('keydown', onKeyDown);
    };
  }, []);

  const toggleBell = () => {
    const next = !bellOpen;
    setBellOpen(next);
    if (next) loadRecent(true);
  };

  const results = [
    ...modules.map((item) => ({ kind: 'module', item })),
    ...analyses.map((item) => ({ kind: 'analysis', item })),
  ];
  const selected = Math.min(activeIndex, Math.max(results.length - 1, 0));

  const clearSearch = () => {
    setQuery('');
    setAnalyses([]);
    setOpen(false);
  };

  const selectResult = (entry) => {
    if (!entry) return;
    if (entry.kind === 'module') onNavigate(entry.item.id);
    else window.location.href = `/report/${entry.item.analysis_id}`;
    clearSearch();
  };

  const onSearchKeyDown = (e) => {
    if (e.key === 'Escape') {
      setOpen(false);
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      setOpen(true);
      setActiveIndex((i) => Math.min(i + 1, Math.max(results.length - 1, 0)));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setActiveIndex((i) => Math.max(i - 1, 0));
    } else if (e.key === 'Enter' && results.length) {
      e.preventDefault();
      selectResult(results[selected]);
    }
  };

  return (
    <header className={`h-16 border-b px-4 sm:px-8 flex items-center justify-between backdrop-blur sticky top-0 z-20 transition-colors duration-200 ${
      dark ? 'border-slate-800/80 bg-[#0a0f1d]/75' : 'border-slate-200/90 bg-white/80 shadow-sm'
    }`}>
      <div className="flex items-center gap-3">
        <button
          onClick={() => setSidebarOpen(true)}
          className={`lg:hidden p-2 rounded-lg border ${
            dark ? 'bg-slate-800 border-slate-700 text-slate-300 hover:text-white' : 'bg-slate-100 border-slate-200 text-slate-700 hover:text-slate-900'
          }`}
        >
          <Menu className="w-5 h-5" />
        </button>

        {/* Live Search for modules and analysis history */}
        <div className="relative hidden sm:block w-72" ref={searchRef}>
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
          <input
            type="text"
            value={query}
            onChange={(e) => { setQuery(e.target.value); setOpen(true); }}
            onFocus={() => setOpen(true)}
            onKeyDown={onSearchKeyDown}
            autoComplete="off"
            aria-label="Search analyses and modules"
            placeholder="Search analysis, code, or modules..."
            className={`w-full pl-9 pr-9 py-1.5 rounded-xl border text-xs transition focus:outline-none focus:border-indigo-500 ${
              dark
                ? 'bg-slate-900/80 border-slate-800 text-slate-200 placeholder:text-slate-500'
                : 'bg-slate-100 border-slate-200 text-slate-800 placeholder:text-slate-400'
            }`}
          />
          {q && (
            <button
              onClick={clearSearch}
              title="Clear search"
              className="absolute right-2.5 top-1/2 -translate-y-1/2 p-0.5 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          )}

          {open && (
            <div className={`absolute left-0 right-0 top-full mt-2 rounded-xl border shadow-2xl overflow-hidden z-50 ${
              dark ? 'bg-[#0d1324] border-slate-700' : 'bg-white border-slate-200'
            }`}>
              {!q ? (
                <p className={`px-3.5 py-3 text-[11px] ${dark ? 'text-slate-400' : 'text-slate-500'}`}>
                  Type to search modules and your past analyses...
                </p>
              ) : (
                <div className="max-h-80 overflow-y-auto py-1">
                  {modules.length > 0 && (
                    <div>
                      <p className={`px-3.5 py-1.5 text-[10px] font-bold uppercase tracking-wider ${
                        dark ? 'text-slate-500' : 'text-slate-400'
                      }`}>Modules</p>
                      {modules.map((m, idx) => {
                        const Icon = m.icon;
                        const isSelected = selected === idx;
                        return (
                          <button
                            key={m.id}
                            onMouseEnter={() => setActiveIndex(idx)}
                            onClick={() => selectResult({ kind: 'module', item: m })}
                            className={`w-full flex items-center gap-2.5 px-3.5 py-2 text-left text-xs transition ${
                              isSelected
                                ? dark ? 'bg-indigo-500/15 text-white' : 'bg-indigo-50 text-slate-900'
                                : dark ? 'text-slate-300 hover:bg-slate-800' : 'text-slate-700 hover:bg-slate-50'
                            }`}
                          >
                            <Icon className="w-3.5 h-3.5 text-indigo-500 shrink-0" />
                            <span className="font-semibold truncate flex-1">{m.label}</span>
                            <ChevronRight className="w-3 h-3 text-slate-400" />
                          </button>
                        );
                      })}
                    </div>
                  )}

                  {analyses.length > 0 && (
                    <div className={modules.length > 0 ? `border-t ${dark ? 'border-slate-800' : 'border-slate-100'}` : ''}>
                      <p className={`px-3.5 py-1.5 text-[10px] font-bold uppercase tracking-wider ${
                        dark ? 'text-slate-500' : 'text-slate-400'
                      }`}>Analyses</p>
                      {analyses.map((a, idx) => {
                        const resultIndex = modules.length + idx;
                        const isSelected = selected === resultIndex;
                        return (
                          <button
                            key={a.analysis_id}
                            onMouseEnter={() => setActiveIndex(resultIndex)}
                            onClick={() => selectResult({ kind: 'analysis', item: a })}
                            className={`w-full flex flex-col px-3.5 py-2 text-left text-xs transition ${
                              isSelected
                                ? dark ? 'bg-indigo-500/15 text-white' : 'bg-indigo-50 text-slate-900'
                                : dark ? 'text-slate-300 hover:bg-slate-800' : 'text-slate-700 hover:bg-slate-50'
                            }`}
                          >
                            <span className="font-semibold truncate">
                              {a.title || a.file_name || a.analysis_id.slice(0, 8)}
                            </span>
                            <span className={`text-[10px] truncate ${dark ? 'text-slate-500' : 'text-slate-500'}`}>
                              {a.input_type || 'analysis'}{a.language ? ` · ${a.language}` : ''}
                              {a.quality_score != null ? ` · Q ${a.quality_score}` : ''}
                              {a.ai_likelihood != null ? ` · AI ${a.ai_likelihood}%` : ''}
                            </span>
                          </button>
                        );
                      })}
                    </div>
                  )}

                  {loading && (
                    <p className={`px-3.5 py-3 text-[11px] ${dark ? 'text-slate-400' : 'text-slate-500'}`}>
                      Searching analyses...
                    </p>
                  )}
                  {!loading && results.length === 0 && (
                    <p className={`px-3.5 py-3 text-[11px] ${dark ? 'text-slate-400' : 'text-slate-500'}`}>
                      No matching modules or analyses.
                    </p>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      <div className="flex items-center gap-3.5">
        {/* Dynamic Day/Night Toggle Switch */}
        <motion.button
          onClick={(e) => toggle(e)}
          whileTap={{ scale: 0.92 }}
          title={dark ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
          className={`relative w-16 h-8 rounded-full p-1 flex items-center justify-between border cursor-pointer transition-colors duration-300 ${
            dark
              ? 'bg-slate-900 border-slate-700 shadow-inner'
              : 'bg-indigo-50/90 border-indigo-200 shadow-inner'
          }`}
        >
          <Sun size={14} className={`z-10 transition-colors ${dark ? 'text-slate-500' : 'text-amber-500'}`} />
          <Moon size={14} className={`z-10 transition-colors ${dark ? 'text-indigo-400' : 'text-slate-400'}`} />
          <motion.div
            className={`absolute w-6 h-6 rounded-full shadow-md flex items-center justify-center ${
              dark
                ? 'bg-gradient-to-tr from-indigo-500 to-purple-600'
                : 'bg-white border border-amber-300 shadow-amber-200/50'
            }`}
            animate={{ x: dark ? 32 : 0 }}
            transition={{ type: 'spring', stiffness: 500, damping: 30 }}
          >
            {dark ? (
              <Moon size={11} className="text-white" />
            ) : (
              <Sun size={11} className="text-amber-500" />
            )}
          </motion.div>
        </motion.button>

        <div className="relative" ref={bellRef}>
          <button
            onClick={toggleBell}
            title="Recent activity"
            aria-label="Recent activity"
            aria-expanded={bellOpen}
            className={`p-2 rounded-xl border transition relative ${
              dark ? 'bg-slate-900/80 border-slate-800 text-slate-300 hover:text-white' : 'bg-slate-100 border-slate-200 text-slate-600 hover:text-slate-900'
            }`}
          >
            <Bell className="w-4 h-4" />
            {hasUnread && (
              <span className="w-2 h-2 rounded-full bg-cyan-400 absolute top-2 right-2 ring-2 ring-indigo-500/20" />
            )}
          </button>

          {bellOpen && (
            <div className={`absolute right-0 top-full mt-2 w-[min(20rem,calc(100vw-1.5rem))] rounded-xl border shadow-2xl overflow-hidden z-50 ${
              dark ? 'bg-[#0d1324] border-slate-700' : 'bg-white border-slate-200'
            }`}>
              <div className={`flex items-center justify-between px-3.5 py-2.5 border-b ${
                dark ? 'border-slate-800' : 'border-slate-100'
              }`}>
                <span className={`text-xs font-bold ${dark ? 'text-slate-200' : 'text-slate-800'}`}>
                  Recent Activity
                </span>
                <button
                  onClick={() => { setBellOpen(false); onNavigate('history'); }}
                  className="text-[11px] font-semibold text-indigo-500 hover:text-indigo-400"
                >
                  View all
                </button>
              </div>
              <div className="max-h-80 overflow-y-auto py-1">
                {recentLoading && (
                  <p className={`px-3.5 py-3 text-[11px] ${dark ? 'text-slate-400' : 'text-slate-500'}`}>
                    Loading recent analyses...
                  </p>
                )}
                {!recentLoading && recentItems.length === 0 && (
                  <p className={`px-3.5 py-3 text-[11px] ${dark ? 'text-slate-400' : 'text-slate-500'}`}>
                    No analyses yet. Run one to see it here.
                  </p>
                )}
                {recentItems.map((a) => (
                  <button
                    key={a.analysis_id}
                    onClick={() => { setBellOpen(false); window.location.href = `/report/${a.analysis_id}`; }}
                    className={`w-full flex flex-col px-3.5 py-2 text-left text-xs transition ${
                      dark ? 'text-slate-300 hover:bg-slate-800' : 'text-slate-700 hover:bg-slate-50'
                    }`}
                  >
                    <span className="font-semibold truncate">
                      {a.title || a.file_name || a.analysis_id.slice(0, 8)}
                    </span>
                    <span className="text-[10px] text-slate-500 truncate">
                      {a.input_type || 'analysis'}{a.language ? ` · ${a.language}` : ''}
                      {a.quality_score != null ? ` · Q ${a.quality_score}` : ''}
                      {a.ai_likelihood != null ? ` · AI ${a.ai_likelihood}%` : ''}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        <div
          onClick={() => onNavigate('profile')}
          className={`flex items-center gap-2.5 cursor-pointer pl-2.5 border-l ${dark ? 'border-slate-800' : 'border-slate-200'}`}
        >
          <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-purple-500 to-indigo-500 flex items-center justify-center text-xs font-bold text-white shadow">
            {currentUser.name.slice(0, 2).toUpperCase()}
          </div>
          <span className={`hidden md:block text-xs font-bold ${dark ? 'text-slate-200' : 'text-slate-800'}`}>{currentUser.name}</span>
        </div>
      </div>
    </header>
  );
}

/* =====================================================================
   2B. FULL REPORT VIEW (/report/<analysis_id>)
   ===================================================================== */
function ReportView({ analysisId }) {
  const { dark } = useTheme();
  const navigate = useNavigate();
  const [rep, setRep] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError('');
    api.get(`/api/history/${analysisId}/report`)
      .then(({ data }) => { if (!cancelled) setRep(data); })
      .catch((e) => { if (!cancelled) setError(errMsg(e, 'Could not load report')); })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [analysisId]);

  const card = `rounded-2xl border p-4 sm:p-5 ${dark ? 'bg-[#0e1424] border-slate-800' : 'bg-white border-slate-200 shadow-sm'}`;
  const muted = dark ? 'text-slate-400' : 'text-slate-500';
  const summary = rep?.summary || {};
  const result = rep?.detail?.result || {};

  return (
    <div className={`min-h-screen ${dark ? 'bg-[#070a13] text-slate-100' : 'bg-slate-50 text-slate-900'}`}>
      <header className={`sticky top-0 z-20 border-b px-4 sm:px-8 h-16 flex items-center gap-3 backdrop-blur ${
        dark ? 'border-slate-800 bg-[#0a0f1d]/80' : 'border-slate-200 bg-white/85'
      }`}>
        <button
          onClick={() => navigate('/?tab=dashboard')}
          className={`flex items-center gap-2 px-3 py-1.5 rounded-xl border text-xs font-semibold transition ${
            dark ? 'border-slate-700 text-slate-300 hover:bg-slate-800' : 'border-slate-200 text-slate-700 hover:bg-slate-100'
          }`}
        >
          <ArrowRight className="w-3.5 h-3.5 rotate-180" />
          Back
        </button>
        <span className="text-sm sm:text-base font-extrabold truncate">
          Analysis Report
          <span className={`ml-2 font-mono text-xs font-normal ${muted}`}>#{analysisId.slice(0, 8)}</span>
        </span>
      </header>

      <div className="max-w-6xl mx-auto p-4 sm:p-6 lg:p-8 space-y-5">
        {loading && <p className={`text-sm ${muted}`}>Loading report...</p>}
        {error && (
          <div className={card}>
            <p className="text-sm text-rose-500 font-semibold">{error}</p>
            <p className={`text-xs mt-2 ${muted}`}>
              Make sure you are signed in and the analysis belongs to your account.
            </p>
          </div>
        )}

        {rep && (
          <>
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
              {[
                ['Type', summary.input_type || '—'],
                ['Quality', summary.quality_score != null ? `${summary.quality_score}/100` : '—'],
                ['AI Likelihood', summary.ai_likelihood != null ? `${summary.ai_likelihood}%` : '—'],
                ['AI Delta', summary.ai_delta != null ? summary.ai_delta : '—'],
                ['Best Score', summary.best_understanding_score != null ? summary.best_understanding_score : '—'],
                ['Quiz Attempts', summary.verification_attempts ?? 0],
              ].map(([label, value]) => (
                <div key={label} className={card}>
                  <p className={`text-[10px] font-bold uppercase tracking-wider ${muted}`}>{label}</p>
                  <p className="mt-1 text-lg font-extrabold truncate capitalize">{String(value)}</p>
                </div>
              ))}
            </div>

            <div className={card}>
              <h2 className="text-sm font-bold mb-2">Original Content</h2>
              <p className={`text-xs sm:text-sm whitespace-pre-wrap break-words max-h-56 overflow-y-auto ${muted}`}>
                {rep.detail?.original_content || 'No content recorded.'}
              </p>
              <div className="mt-3 flex flex-wrap gap-2 text-[11px]">
                {rep.detail?.file_name && <span className={`px-2 py-1 rounded-lg ${dark ? 'bg-slate-800' : 'bg-slate-100'}`}>File: {rep.detail.file_name}</span>}
                {rep.detail?.language && <span className={`px-2 py-1 rounded-lg ${dark ? 'bg-slate-800' : 'bg-slate-100'}`}>Language: {rep.detail.language}</span>}
                {result.readability_score != null && <span className={`px-2 py-1 rounded-lg ${dark ? 'bg-slate-800' : 'bg-slate-100'}`}>Readability: {result.readability_score}</span>}
                {result.complexity && <span className={`px-2 py-1 rounded-lg ${dark ? 'bg-slate-800' : 'bg-slate-100'}`}>Complexity: {result.complexity}</span>}
              </div>
            </div>

            <div className="grid lg:grid-cols-2 gap-5">
              <div className={card}>
                <h2 className="text-sm font-bold mb-3">Issues Found ({result.issues?.length || 0})</h2>
                {result.issues?.length ? (
                  <ul className="space-y-2 text-xs">
                    {result.issues.map((issue, i) => (
                      <li key={i} className={`p-2.5 rounded-xl border ${dark ? 'border-slate-800 bg-slate-900/50' : 'border-slate-100 bg-slate-50'}`}>
                        {typeof issue === 'string' ? issue : JSON.stringify(issue)}
                      </li>
                    ))}
                  </ul>
                ) : <p className={`text-xs ${muted}`}>No issues reported.</p>}
              </div>

              <div className={card}>
                <h2 className="text-sm font-bold mb-3">Recommendations ({result.recommendations?.length || 0})</h2>
                {result.recommendations?.length ? (
                  <ul className="space-y-2 text-xs">
                    {result.recommendations.map((rec, i) => (
                      <li key={i} className={`p-2.5 rounded-xl border ${dark ? 'border-slate-800 bg-slate-900/50' : 'border-slate-100 bg-slate-50'}`}>
                        {typeof rec === 'string' ? rec : JSON.stringify(rec)}
                      </li>
                    ))}
                  </ul>
                ) : <p className={`text-xs ${muted}`}>No recommendations.</p>}
              </div>
            </div>

            {(rep.detail?.transformation || rep.detail?.verification?.length > 0) && (
              <div className={card}>
                <h2 className="text-sm font-bold mb-3">Follow-up Activity</h2>
                <div className="flex flex-wrap gap-2 text-xs">
                  {rep.detail?.transformation && (
                    <span className={`px-3 py-1.5 rounded-xl ${dark ? 'bg-indigo-500/15 text-indigo-300' : 'bg-indigo-50 text-indigo-700'}`}>
                      Rewritten via {rep.detail.transformation.method || 'transformation'}
                    </span>
                  )}
                  {rep.detail?.verification?.map((t) => (
                    <span key={t.test_id} className={`px-3 py-1.5 rounded-xl ${dark ? 'bg-emerald-500/15 text-emerald-300' : 'bg-emerald-50 text-emerald-700'}`}>
                      {t.num_questions} quiz questions · {t.attempts.length} attempt(s)
                    </span>
                  ))}
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}

/* =====================================================================
   3. DASHBOARD MODULE COMPONENT
   ===================================================================== */
function timeAgoLabel(value) {
  if (!value) return '';
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return '';
  const seconds = Math.max(0, Math.floor((Date.now() - d.getTime()) / 1000));
  if (seconds < 60) return 'Just now';
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes} min ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours} hour${hours > 1 ? 's' : ''} ago`;
  const days = Math.floor(hours / 24);
  if (days < 7) return `${days} day${days > 1 ? 's' : ''} ago`;
  return d.toLocaleDateString();
}

function DashboardModule({ onNavigate, currentUser }) {
  const { dark } = useTheme();
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState('');

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setLoadError('');
    api.get('/api/history/summary')
      .then(({ data }) => {
        if (!cancelled) setSummary(data);
      })
      .catch(() => {
        if (!cancelled) setLoadError('Could not load your dashboard summary. Refresh the page and try again.');
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => { cancelled = true; };
  }, []);

  const metricValue = (key) => {
    if (loading && !summary) return '…';
    if (loadError && !summary) return '—';
    return String(summary?.[key] ?? 0);
  };

  const metricCards = [
    { title: 'Total Analyses', count: metricValue('total_analyses'), color: 'from-blue-600 to-indigo-600', icon: Layers },
    { title: 'Rewrites Done', count: metricValue('rewrites_done'), color: 'from-emerald-500 to-teal-600', icon: RefreshCw },
    { title: 'Bugs Found', count: metricValue('bugs_found'), color: 'from-amber-500 to-orange-600', icon: Bug },
    { title: 'Verification Tests', count: metricValue('verification_tests'), color: 'from-purple-600 to-pink-600', icon: CheckCircle2 },
  ];

  const recentActivity = (summary?.recent || []).map((item) => ({
    ...item,
    label: item.input_type === 'code' ? 'Code Analysis' : 'Text Analysis',
    icon: item.input_type === 'code' ? Code2 : FileText,
    color: item.input_type === 'code' ? 'text-cyan-500' : 'text-indigo-500',
    detail: item.title || item.file_name || '',
    time: timeAgoLabel(item.created_at),
  }));

  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <div>
        <h1 className={`text-2xl font-black ${dark ? 'text-white' : 'text-slate-900'}`}>
          Good Day, {currentUser.name} 👋
        </h1>
        <p className={`text-xs ${dark ? 'text-slate-400' : 'text-slate-600'} mt-1 font-medium`}>
          Overview of your AI content verification and code analytics.
        </p>
      </div>

      {/* 4 Colored Metric Cards with Dynamic Hover Lift */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {metricCards.map((m, i) => {
          const Icon = m.icon;
          return (
            <motion.div
              key={i}
              whileHover={{ y: -4, scale: 1.02 }}
              transition={{ duration: 0.2 }}
              className={`p-5 rounded-2xl bg-gradient-to-br ${m.color} text-white shadow-lg relative overflow-hidden border border-white/20`}
            >
              <div className="absolute top-3 right-3 opacity-20">
                <Icon className="w-12 h-12" />
              </div>
              <p className="text-xs font-semibold text-white/80">{m.title}</p>
              <h2 className="text-3xl font-black mt-2">{m.count}</h2>
            </motion.div>
          );
        })}
      </div>

      {/* Quick Action Tabs */}
      <div className="space-y-2.5">
        <h3 className={`text-xs font-bold uppercase tracking-wider ${dark ? 'text-slate-400' : 'text-slate-600'}`}>
          Quick Operations
        </h3>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          {[
            { id: 'text-analysis', label: 'Analyze Text', icon: FileText, color: 'text-indigo-500' },
            { id: 'code-analysis', label: 'Analyze Code', icon: Code2, color: 'text-cyan-500' },
            { id: 'rewriter', label: 'Rewrite Content', icon: RefreshCw, color: 'text-purple-500' },
            { id: 'verification', label: 'Run Verification', icon: CheckCircle2, color: 'text-emerald-500' },
          ].map((action) => {
            const Icon = action.icon;
            return (
              <motion.button
                key={action.id}
                whileHover={{ y: -3, scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={() => onNavigate(action.id)}
                className={`p-3.5 rounded-xl border text-xs font-bold flex items-center justify-center gap-2.5 transition ${
                  dark
                    ? 'bg-slate-900/80 border-slate-800 hover:border-indigo-500/50 text-slate-200 hover:bg-slate-850'
                    : 'bg-white border-slate-200 hover:border-indigo-400 text-slate-800 shadow-sm hover:bg-slate-50'
                }`}
              >
                <Icon className={`w-4 h-4 ${action.color}`} />
                <span>{action.label}</span>
              </motion.button>
            );
          })}
        </div>
      </div>

      {/* Two Column Section */}
      <div className="grid lg:grid-cols-12 gap-6">
        {/* Recent Activity List */}
        <div className={`lg:col-span-7 rounded-2xl border p-5 space-y-4 ${
          dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
        }`}>
          <div className="flex justify-between items-center">
            <h3 className={`text-sm font-bold ${dark ? 'text-white' : 'text-slate-900'}`}>Recent Activity</h3>
            <button onClick={() => onNavigate('pdf-upload')} className="text-xs text-indigo-500 font-bold hover:underline">
              View History
            </button>
          </div>

          <div className="space-y-3">
            {loading && !summary && (
              <div className={`flex items-center justify-center gap-2 p-4 rounded-xl border text-xs font-semibold ${
                dark ? 'bg-[#0b101e] border-slate-800/80 text-slate-400' : 'bg-slate-50 border-slate-200 text-slate-500'
              }`}>
                <RefreshCw className="w-3.5 h-3.5 animate-spin text-indigo-500" />
                Loading recent activity...
              </div>
            )}
            {loadError && !summary && (
              <p className="text-xs text-red-500 font-semibold">{loadError}</p>
            )}
            {!loading && summary && recentActivity.length === 0 && (
              <p className="text-xs text-slate-500 text-center py-4">
                No analyses yet. Start with one of the quick operations above.
              </p>
            )}
            {recentActivity.map((a) => {
              const Icon = a.icon;
              return (
                <button
                  key={a.analysis_id}
                  type="button"
                  onClick={() => { window.location.href = `/report/${a.analysis_id}`; }}
                  className={`w-full flex items-center justify-between gap-2 p-3 rounded-xl border text-xs text-left transition ${
                    dark ? 'bg-[#0b101e] border-slate-800/80 hover:border-indigo-500/50' : 'bg-slate-50 border-slate-200 hover:border-indigo-400'
                  }`}
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <div className={`p-2 rounded-lg border shrink-0 ${dark ? 'bg-slate-800/80 border-slate-700/60' : 'bg-white border-slate-200 shadow-xs'} ${a.color}`}>
                      <Icon className="w-4 h-4" />
                    </div>
                    <div className="min-w-0">
                      <p className={`font-bold truncate ${dark ? 'text-slate-200' : 'text-slate-800'}`}>{a.label}</p>
                      {a.detail && (
                        <p className="text-[10px] text-slate-500 truncate max-w-[150px] sm:max-w-[220px]">{a.detail}</p>
                      )}
                    </div>
                  </div>
                  <span className="text-slate-500 text-[11px] shrink-0">{a.time}</span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Motivational Banner Card */}
        <div className={`lg:col-span-5 rounded-2xl border p-6 flex flex-col justify-between relative overflow-hidden ${
          dark
            ? 'bg-gradient-to-br from-indigo-950/60 via-[#13112c] to-purple-950/60 border-indigo-500/30'
            : 'bg-gradient-to-br from-indigo-50 via-purple-50 to-pink-50 border-indigo-200 shadow-sm'
        }`}>
          <div className="space-y-3 relative z-10">
            <h3 className={`text-xl font-black leading-snug ${dark ? 'text-white' : 'text-slate-900'}`}>
              Deep Analysis... <br />
              Targeted Transformation... <br />
              <span className="text-indigo-500 font-black">Verified Understanding.</span>
            </h3>
            <p className={`text-xs max-w-xs ${dark ? 'text-slate-400' : 'text-slate-600'}`}>
              Test knowledge with algorithmic questions derived directly from your submitted content.
            </p>
          </div>

          <div className="pt-6 relative z-10">
            <motion.button
              whileHover={{ scale: 1.03 }}
              whileTap={{ scale: 0.97 }}
              onClick={() => onNavigate('text-analysis')}
              className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-bold text-xs shadow-lg shadow-indigo-600/30 border border-indigo-400/40 transition"
            >
              Start Analysis →
            </motion.button>
          </div>

          <div className="absolute right-3 bottom-2 opacity-15 pointer-events-none">
            <Sparkles className="w-36 h-36 text-indigo-500" />
          </div>
        </div>
      </div>
    </div>
  );
}

/* =====================================================================
   4. TEXT ANALYSIS MODULE COMPONENT (WITH BORDERED TABS)
   ===================================================================== */
const TEXT_FILE_RE = /\.(txt|md|pdf|docx)$/i;
const CODE_FILE_RE = /\.(py|java|c|h|cpp|cc|cxx|hpp|js|jsx|ts|tsx|html|htm|css|sql)$/i;

function UploadDropzone({ accept, onFile, busy, dark, hint, uploadingText }) {
  const [dragging, setDragging] = useState(false);

  const handleFiles = (files) => {
    const file = files && files[0];
    if (file) onFile(file);
  };

  return (
    <label
      onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        if (!busy) handleFiles(e.dataTransfer.files);
      }}
      className={`block border-2 border-dashed rounded-2xl p-8 text-center space-y-2 cursor-pointer transition ${
        dragging
          ? 'border-indigo-500 bg-indigo-50/70 dark:bg-indigo-950/40'
          : dark
          ? 'border-slate-800 hover:border-indigo-500/50 bg-[#0b101e]'
          : 'border-slate-300 hover:border-indigo-400 bg-slate-50'
      }`}
    >
      <input
        type="file"
        accept={accept}
        disabled={busy}
        className="sr-only"
        onChange={(e) => {
          handleFiles(e.target.files);
          e.target.value = '';
        }}
      />
      <UploadCloud className={`w-10 h-10 text-indigo-500 mx-auto ${busy ? 'animate-pulse' : ''}`} />
      <p className={`text-xs font-bold ${dark ? 'text-slate-300' : 'text-slate-700'}`}>
        {busy ? (uploadingText || 'Uploading and analyzing...') : 'Drag & drop your file here, or tap to choose a file'}
      </p>
      <p className={`text-[10px] ${dark ? 'text-slate-500' : 'text-slate-400'}`}>{hint}</p>
    </label>
  );
}

const CODE_LANGUAGES = ['python', 'javascript', 'java', 'c', 'cpp', 'html', 'css', 'sql'];

function useContentTypeHint(text, expectedKind) {
  const [detection, setDetection] = useState(null);

  useEffect(() => {
    const value = (text || '').trim();
    if (!value) {
      setDetection(null);
      return;
    }
    let active = true;
    const timer = setTimeout(async () => {
      try {
        const { data } = await api.post('/api/analyze/detect', { content: value });
        if (active) setDetection(data);
      } catch {
        if (active) setDetection(null);
      }
    }, 350);
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [text]);

  return {
    detection,
    mismatch: Boolean(detection && detection.kind !== expectedKind),
  };
}

function ContentTypeAlert({ detection, expectedKind, onSwitch, dark }) {
  const isCode = detection?.kind === 'code';
  const lang = detection?.language ? detection.language.toUpperCase() : 'SOURCE';
  const message = expectedKind === 'text'
    ? `This looks like ${isCode ? `${lang} code` : 'code'}, not plain text. Paste code in the Code Analysis module instead.`
    : 'This looks like plain text, not source code. Paste prose in the Text Analysis module instead.';

  return (
    <div className={`p-3 rounded-xl border flex flex-wrap items-center justify-between gap-2 text-xs ${
      dark ? 'bg-amber-500/10 border-amber-500/30 text-amber-300' : 'bg-amber-50 border-amber-300 text-amber-800'
    }`}>
      <span className="font-semibold flex items-center gap-2">
        <AlertTriangle className="w-4 h-4 shrink-0" />
        {message}
      </span>
      <button
        type="button"
        onClick={onSwitch}
        className={`px-3 py-1.5 rounded-lg font-bold border text-[11px] transition ${
          dark ? 'bg-amber-500/20 border-amber-500/40 hover:bg-amber-500/30' : 'bg-white border-amber-300 hover:bg-amber-100'
        }`}
      >
        {expectedKind === 'text' ? 'Open Code Analysis →' : 'Open Text Analysis →'}
      </button>
    </div>
  );
}

function TextAnalysisModule({ onNavigate, setSharedAnalysis, setSharedContent, handoffContent, setHandoffContent }) {
  const { dark } = useTheme();
  const [tab, setTab] = useState('paste');
  const [content, setContent] = useState(handoffContent || '');
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [uploadedFile, setUploadedFile] = useState('');
  const { detection, mismatch } = useContentTypeHint(tab === 'paste' ? content : '', 'text');
  const wrongType = mismatch || /Code Analysis module/.test(error);

  useEffect(() => {
    if (handoffContent && setHandoffContent) setHandoffContent('');
  }, []);

  const handleFileUpload = async (file) => {
    if (!TEXT_FILE_RE.test(file.name)) {
      setError('Please upload a PDF, DOCX, TXT, or MD file for text analysis.');
      return;
    }
    setAnalyzing(true);
    setError('');
    setResult(null);
    try {
      const form = new FormData();
      form.append('file', file);
      const { data } = await api.post('/api/analyze/upload', form);
      setResult(data);
      setUploadedFile(file.name);
      if (setSharedAnalysis) setSharedAnalysis(data);
      try {
        const { data: detail } = await api.get(`/api/history/${data.analysis_id}`);
        if (detail?.original_content != null) setContent(detail.original_content);
        if (setSharedContent) setSharedContent(detail.original_content || '');
      } catch {
        if (setSharedContent) setSharedContent('');
      }
      setTab('paste');
    } catch (e) {
      setError(errMsg(e, 'File upload failed'));
    } finally {
      setAnalyzing(false);
    }
  };

  const sampleRecent = [
    { name: 'Research_Paper.pdf', type: 'PDF Document', result: '92% Human', color: 'bg-emerald-500/20 text-emerald-500 border border-emerald-500/30', date: 'Today, 2:40 PM' },
    { name: 'Assignment_Draft.docx', type: 'DOCX File', result: '78% AI', color: 'bg-red-500/20 text-red-500 border border-red-500/30', date: 'Yesterday, 6:15 PM' },
  ];

  const runAnalysis = async () => {
    if (!content.trim()) return;
    setAnalyzing(true);
    setError('');
    setResult(null);
    try {
      const { data } = await api.post('/api/analyze/text', { content, title: null });
      setResult(data);
      if (setSharedAnalysis) setSharedAnalysis(data);
      if (setSharedContent) setSharedContent(content);
    } catch (e) {
      setError(errMsg(e, 'Analysis failed'));
    } finally {
      setAnalyzing(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className={`text-2xl font-black ${dark ? 'text-white' : 'text-slate-900'}`}>Text Analysis</h1>
        <p className={`text-xs ${dark ? 'text-slate-400' : 'text-slate-600'} mt-1 font-medium`}>
          Evaluate readability, vocabulary complexity, repetition, and AI-likelihood.
        </p>
      </div>

      <div className="grid lg:grid-cols-12 gap-6">
        {/* Left Input Box */}
        <div className={`lg:col-span-8 rounded-2xl border p-5 space-y-4 ${
          dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
        }`}>
          {/* Bordered Segmented Tabs */}
          <div className="flex flex-wrap items-center justify-between gap-2 border-b pb-3.5" style={{ borderColor: dark ? 'rgba(51, 65, 85, 0.5)' : '#e2e8f0' }}>
            <div className={`inline-flex items-center gap-1.5 p-1 rounded-xl border shadow-inner shrink-0 ${
              dark ? 'border-slate-800 bg-slate-950/70' : 'border-slate-200 bg-slate-100/90'
            }`}>
              <motion.button
                whileTap={{ scale: 0.97 }}
                onClick={() => setTab('paste')}
                className={`px-3 sm:px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all whitespace-nowrap ${
                  tab === 'paste'
                    ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
                    : dark
                    ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
                    : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
                }`}
              >
                <FileText className="w-3.5 h-3.5" />
                Paste Text
              </motion.button>
              <motion.button
                whileTap={{ scale: 0.97 }}
                onClick={() => setTab('upload')}
                className={`px-3 sm:px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all whitespace-nowrap ${
                  tab === 'upload'
                    ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
                    : dark
                    ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
                    : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
                }`}
              >
                <UploadCloud className="w-3.5 h-3.5" />
                Upload File
              </motion.button>
            </div>

            <div className="flex items-center gap-2 min-w-0 ml-auto">
              {uploadedFile && (
                <span className={`text-[10px] font-semibold truncate max-w-[160px] px-2 py-0.5 rounded-md ${
                  dark ? 'bg-indigo-500/15 text-indigo-300' : 'bg-indigo-50 text-indigo-600'
                }`} title={uploadedFile}>
                  {uploadedFile}
                </span>
              )}
              <span className={`text-[11px] font-mono font-medium shrink-0 ${dark ? 'text-slate-500' : 'text-slate-400'}`}>
                Limit: 5,000 words
              </span>
            </div>
          </div>

          {tab === 'paste' ? (
            <div className="space-y-2">
              <textarea
                value={content}
                onChange={(e) => setContent(e.target.value)}
                placeholder="Paste or write your text document here to analyze..."
                rows={8}
                className={`w-full p-4 rounded-xl border text-xs transition resize-none leading-relaxed focus:outline-none focus:border-indigo-500 ${
                  dark
                    ? 'bg-[#0b101e] border-slate-800 text-slate-100 placeholder:text-slate-500'
                    : 'bg-slate-50 border-slate-200 text-slate-900 placeholder:text-slate-400'
                }`}
              />
              <div className={`flex justify-between text-[11px] font-medium ${dark ? 'text-slate-500' : 'text-slate-500'}`}>
                <span>Supports plain text & Markdown format</span>
                <span>{content.length} characters</span>
              </div>
            </div>
          ) : (
            <UploadDropzone
              accept=".txt,.md,.pdf,.docx"
              onFile={handleFileUpload}
              busy={analyzing}
              dark={dark}
              hint="Supports PDF, DOCX, TXT, MD · Max 5 MB"
            />
          )}

          {wrongType && (
            <ContentTypeAlert
              detection={detection || { kind: 'code', language: null }}
              expectedKind="text"
              dark={dark}
              onSwitch={() => {
                if (setHandoffContent) setHandoffContent(content);
                onNavigate('code-analysis');
              }}
            />
          )}

          <div className="flex justify-between items-center pt-2">
            {error && <span className="text-red-500 text-xs font-semibold">{error}</span>}
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={runAnalysis}
              disabled={analyzing || !content.trim()}
              className="ml-auto px-6 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-bold text-xs shadow-lg shadow-indigo-600/30 border border-indigo-400/40 hover:shadow-indigo-600/50 transition disabled:opacity-50 flex items-center gap-2"
            >
              {analyzing ? (
                <>
                  <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                  Analyzing Content...
                </>
              ) : (
                'Analyze Text'
              )}
            </motion.button>
          </div>

          {/* Analysis Results View */}
          {result && (
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              className={`p-5 rounded-2xl border space-y-4 ${
                dark
                  ? 'bg-indigo-950/20 border-indigo-500/40 text-slate-100'
                  : 'bg-indigo-50/70 border-indigo-200 text-slate-900'
              }`}
            >
              <div className="flex items-center justify-between border-b pb-3" style={{ borderColor: dark ? 'rgba(99, 102, 241, 0.2)' : 'rgba(99, 102, 241, 0.15)' }}>
                <span className="text-xs font-bold text-indigo-600 dark:text-indigo-300">Analysis Summary</span>
                <span className="px-2.5 py-1 rounded-md bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 text-[10px] font-bold border border-emerald-500/30">
                  {result.metrics?.ai_verdict || result.ai_verdict || 'Evaluation Complete'}
                </span>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                <div className={`p-3 rounded-xl border ${dark ? 'bg-[#0b101e] border-slate-800' : 'bg-white border-slate-200'}`}>
                  <p className="text-[10px] text-slate-500">Quality Score</p>
                  <p className="text-base font-extrabold text-indigo-500 mt-1">{result.quality_score}/100</p>
                </div>
                <div className={`p-3 rounded-xl border ${dark ? 'bg-[#0b101e] border-slate-800' : 'bg-white border-slate-200'}`}>
                  <p className="text-[10px] text-slate-500">AI Likelihood</p>
                  <p className="text-base font-extrabold text-red-500 mt-1">{result.ai_likelihood}%</p>
                </div>
                <div className={`p-3 rounded-xl border ${dark ? 'bg-[#0b101e] border-slate-800' : 'bg-white border-slate-200'}`}>
                  <p className="text-[10px] text-slate-500">Human Likelihood</p>
                  <p className="text-base font-extrabold text-emerald-500 mt-1">{100 - (result.ai_likelihood ?? 0)}%</p>
                </div>
                <div className={`p-3 rounded-xl border ${dark ? 'bg-[#0b101e] border-slate-800' : 'bg-white border-slate-200'}`}>
                  <p className="text-[10px] text-slate-500">Readability</p>
                  <p className="text-base font-extrabold text-purple-500 mt-1">{result.readability_score ?? '—'}/100</p>
                </div>
              </div>

              {(result.issues || []).length > 0 && (
                <div className="space-y-1.5 pt-1">
                  <p className={`text-xs font-bold ${dark ? 'text-slate-300' : 'text-slate-800'}`}>Identified Patterns</p>
                  <ul className="list-disc ml-5 text-[11px] text-slate-600 dark:text-slate-400 space-y-1">
                    {(result.issues || []).map((iss, k) => <li key={k}>{iss}</li>)}
                  </ul>
                </div>
              )}

              <div className="flex flex-wrap gap-2.5 pt-2">
                <button
                  onClick={() => onNavigate('rewriter')}
                  className="px-4 py-2 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 text-white text-xs font-bold shadow-md shadow-indigo-600/20 border border-indigo-400/40 hover:opacity-95 transition"
                >
                  Knowledge Rewriter
                </button>
                <button
                  onClick={() => onNavigate('verification')}
                  className="px-4 py-2 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 text-white text-xs font-bold shadow-md shadow-emerald-600/20 border border-emerald-400/40 hover:opacity-95 transition"
                >
                  Knowledge Verification
                </button>
                <button
                  onClick={() => { setResult(null); setContent(''); }}
                  className={`px-4 py-2 rounded-xl text-xs font-bold border transition ${
                    dark ? 'bg-slate-800 text-slate-300 border-slate-700 hover:bg-slate-700' : 'bg-slate-100 text-slate-700 border-slate-300 hover:bg-slate-200'
                  }`}
                >
                  New Analysis
                </button>
              </div>
            </motion.div>
          )}
        </div>

        {/* Right Info Box */}
        <div className={`lg:col-span-4 rounded-2xl border p-5 space-y-4 ${
          dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
        }`}>
          <h3 className={`text-xs font-bold uppercase tracking-wider ${dark ? 'text-white' : 'text-slate-900'}`}>
            Analysis Metrics Guide
          </h3>
          <p className={`text-xs leading-relaxed ${dark ? 'text-slate-400' : 'text-slate-600'}`}>
            Nexus evaluates sentence burstiness, vocabulary entropy, and repetition to provide a multidimensional assessment rather than relying on a single classifier.
          </p>

          <div className={`pt-3 border-t space-y-2.5 ${dark ? 'border-slate-800' : 'border-slate-200'}`}>
            <h4 className={`text-xs font-bold ${dark ? 'text-slate-300' : 'text-slate-700'}`}>Supported Formats</h4>
            <div className="flex flex-wrap gap-2 text-[10px] font-mono">
              {['PDF', 'DOC', 'DOCX', 'TXT', 'MD'].map((fmt) => (
                <span key={fmt} className={`px-2.5 py-1 rounded-lg border font-bold ${
                  dark ? 'bg-slate-800 border-slate-700 text-indigo-400' : 'bg-indigo-50 border-indigo-200 text-indigo-700'
                }`}>
                  {fmt}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Recent Analyses Table with Borders */}
      <div className={`rounded-2xl border p-5 space-y-4 ${
        dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
      }`}>
        <div className="flex justify-between items-center">
          <h3 className={`text-sm font-bold ${dark ? 'text-white' : 'text-slate-900'}`}>Recent Analysis History</h3>
          <button onClick={() => onNavigate('pdf-upload')} className="text-xs text-indigo-500 font-bold hover:underline">
            View All Records
          </button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className={`border-b ${dark ? 'border-slate-800 text-slate-400' : 'border-slate-200 text-slate-500'}`}>
                <th className="pb-3 font-semibold">Document Name</th>
                <th className="pb-3 font-semibold">Format</th>
                <th className="pb-3 font-semibold">Result</th>
                <th className="pb-3 font-semibold">Timestamp</th>
              </tr>
            </thead>
            <tbody className={`divide-y ${dark ? 'divide-slate-800/60' : 'divide-slate-200'}`}>
              {sampleRecent.map((r, i) => (
                <tr key={i} className={dark ? 'hover:bg-slate-800/30' : 'hover:bg-slate-50'}>
                  <td className={`py-3 font-semibold ${dark ? 'text-slate-200' : 'text-slate-800'}`}>{r.name}</td>
                  <td className={`py-3 ${dark ? 'text-slate-400' : 'text-slate-600'}`}>{r.type}</td>
                  <td className="py-3">
                    <span className={`px-2.5 py-1 rounded-md text-[10px] font-bold ${r.color}`}>
                      {r.result}
                    </span>
                  </td>
                  <td className={`py-3 ${dark ? 'text-slate-500' : 'text-slate-400'}`}>{r.date}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

/* =====================================================================
   5. CODE ANALYSIS MODULE COMPONENT (WITH BORDERED TABS)
   ===================================================================== */
function CodeAnalysisModule({ setSharedAnalysis, setSharedContent, setHandoffContent, handoffContent, onNavigate } = {}) {
  const { dark } = useTheme();
  const [codeTab, setCodeTab] = useState('paste');
  const [language, setLanguage] = useState('python');
  const [code, setCode] = useState(handoffContent || '');
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [uploadedFile, setUploadedFile] = useState('');
  const { detection, mismatch } = useContentTypeHint(codeTab === 'paste' ? code : '', 'code');
  const wrongType = mismatch || /Text Analysis module/.test(error);

  useEffect(() => {
    if (handoffContent && setHandoffContent) setHandoffContent('');
  }, []);

  useEffect(() => {
    if (
      detection?.kind === 'code' &&
      detection.language &&
      CODE_LANGUAGES.includes(detection.language)
    ) {
      setLanguage(detection.language);
    }
  }, [detection?.kind, detection?.language]);

  const handleFileUpload = async (file) => {
    if (!CODE_FILE_RE.test(file.name)) {
      setError('Please upload a supported source code file (Python, JavaScript, Java, C/C++, HTML, CSS, or SQL).');
      return;
    }
    setAnalyzing(true);
    setError('');
    setResult(null);
    try {
      const form = new FormData();
      form.append('file', file);
      const { data } = await api.post('/api/analyze/upload', form);
      setResult(data);
      setUploadedFile(file.name);
      if (data.language) setLanguage(data.language);
      if (setSharedAnalysis) setSharedAnalysis(data);
      try {
        const { data: detail } = await api.get(`/api/history/${data.analysis_id}`);
        if (detail?.original_content != null) setCode(detail.original_content);
        if (setSharedContent) setSharedContent(detail.original_content || '');
      } catch {
        if (setSharedContent) setSharedContent('');
      }
      setCodeTab('paste');
    } catch (e) {
      setError(errMsg(e, 'File upload failed'));
    } finally {
      setAnalyzing(false);
    }
  };

  const runAnalysis = async () => {
    if (!code.trim()) return;
    setAnalyzing(true);
    setError('');
    setResult(null);
    try {
      const { data } = await api.post('/api/analyze/code', { code: code, language });
      setResult(data);
      if (setSharedAnalysis) setSharedAnalysis(data);
      if (setSharedContent) setSharedContent(code);
    } catch (e) {
      setError(errMsg ? errMsg(e, 'Code analysis failed') : 'Code analysis failed');
    } finally {
      setAnalyzing(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className={`text-2xl font-black ${dark ? 'text-white' : 'text-slate-900'}`}>Code Analysis</h1>
        <p className={`text-xs ${dark ? 'text-slate-400' : 'text-slate-600'} mt-1 font-medium`}>
          Evaluate code syntax, complexity, function organization, maintainability, and AI characteristics.
        </p>
      </div>

      <div className="grid lg:grid-cols-12 gap-6">
        {/* Code Editor Box with Bordered Tabs */}
        <div className={`lg:col-span-7 rounded-2xl border p-5 space-y-4 ${
          dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
        }`}>
          <div className="flex flex-wrap items-center justify-between gap-2 border-b pb-3.5" style={{ borderColor: dark ? 'rgba(51, 65, 85, 0.5)' : '#e2e8f0' }}>
            {/* Bordered Tab Switcher */}
            <div className={`inline-flex items-center gap-1.5 p-1 rounded-xl border shadow-inner shrink-0 ${
              dark ? 'border-slate-800 bg-slate-950/70' : 'border-slate-200 bg-slate-100/90'
            }`}>
              <motion.button
                whileTap={{ scale: 0.97 }}
                onClick={() => setCodeTab('paste')}
                className={`px-3 sm:px-3.5 py-1.5 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all whitespace-nowrap ${
                  codeTab === 'paste'
                    ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
                    : dark
                    ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
                    : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
                }`}
              >
                <Code2 className="w-3.5 h-3.5" />
                Paste Code
              </motion.button>
              <motion.button
                whileTap={{ scale: 0.97 }}
                onClick={() => setCodeTab('upload')}
                className={`px-3 sm:px-3.5 py-1.5 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all whitespace-nowrap ${
                  codeTab === 'upload'
                    ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
                    : dark
                    ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
                    : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
                }`}
              >
                <UploadCloud className="w-3.5 h-3.5" />
                Upload File
              </motion.button>
            </div>

            <div className="flex items-center gap-2 min-w-0 ml-auto">
              {uploadedFile && (
                <span className={`text-[10px] font-semibold truncate max-w-[140px] px-2 py-0.5 rounded-md ${
                  dark ? 'bg-indigo-500/15 text-indigo-300' : 'bg-indigo-50 text-indigo-600'
                }`} title={uploadedFile}>
                  {uploadedFile}
                </span>
              )}
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className={`px-3 py-1.5 rounded-xl border text-xs font-semibold focus:outline-none focus:border-indigo-500 ${
                  dark ? 'bg-[#0b101e] border-slate-800 text-slate-200' : 'bg-slate-50 border-slate-200 text-slate-800'
                }`}
              >
                <option value="python">Python</option>
                <option value="javascript">JavaScript</option>
                <option value="java">Java</option>
                <option value="c">C</option>
                <option value="cpp">C++</option>
                <option value="html">HTML</option>
                <option value="css">CSS</option>
                <option value="sql">SQL</option>
              </select>
            </div>
          </div>

          {codeTab === 'upload' ? (
            <UploadDropzone
              accept=".py,.java,.c,.h,.cpp,.cc,.cxx,.hpp,.js,.jsx,.ts,.tsx,.html,.htm,.css,.sql"
              onFile={handleFileUpload}
              busy={analyzing}
              dark={dark}
              hint="Supports Python, JavaScript, Java, C/C++, HTML, CSS, SQL · Max 5 MB"
            />
          ) : (
            <div className={`rounded-xl border p-4 font-mono text-xs ${
              dark ? 'bg-[#090d16] border-slate-800 text-slate-200' : 'bg-slate-50 border-slate-200 text-slate-900'
            }`}>
              <textarea
                value={code}
                onChange={(e) => setCode(e.target.value)}
                rows={11}
                placeholder={`# Write or paste your ${language} code here to analyze...`}
                className="w-full bg-transparent border-0 p-0 focus:outline-none font-mono resize-none leading-relaxed"
              />
            </div>
          )}

          {wrongType && (
            <ContentTypeAlert
              detection={detection || { kind: 'text', language: null }}
              expectedKind="code"
              dark={dark}
              onSwitch={() => {
                if (setHandoffContent) setHandoffContent(code);
                onNavigate('text-analysis');
              }}
            />
          )}

          <div className="flex justify-between items-center">
            {error && <p className="text-red-500 text-xs font-semibold">{error}</p>}
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={runAnalysis}
              disabled={analyzing || !code.trim()}
              className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-bold text-xs shadow-lg shadow-indigo-600/30 border border-indigo-400/40 hover:scale-105 active:scale-95 transition disabled:opacity-50 ml-auto flex items-center gap-2"
            >
              {analyzing ? (
                <>
                  <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                  Analyzing Code...
                </>
              ) : (
                'Run Code Analysis'
              )}
            </motion.button>
          </div>
        </div>

        {/* Analysis Result Side Card with Borders */}
        {result ? (
          <motion.div
            initial={{ opacity: 0, scale: 0.97 }}
            animate={{ opacity: 1, scale: 1 }}
            className={`lg:col-span-5 rounded-2xl border p-5 space-y-4 ${
              dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
            }`}
          >
            <h3 className={`text-sm font-bold ${dark ? 'text-white' : 'text-slate-900'}`}>Code Analysis Report</h3>

            <div className={`p-4 rounded-xl border flex items-center gap-4 ${
              dark ? 'bg-[#0b101e] border-slate-800' : 'bg-slate-50 border-slate-200'
            }`}>
              <div className="relative w-16 h-16 rounded-full border-4 border-indigo-500/20 border-t-indigo-500 flex items-center justify-center shrink-0">
                <span className={`text-base font-black ${dark ? 'text-white' : 'text-slate-900'}`}>{100 - (result.ai_likelihood ?? 0)}%</span>
              </div>
              <div className="flex-1">
                <div className="flex items-center justify-between text-xs font-semibold">
                  <span className="text-red-500">AI: {result.ai_likelihood ?? 0}%</span>
                  <span className="text-emerald-500">Human: {100 - (result.ai_likelihood ?? 0)}%</span>
                </div>
                <p className={`text-[11px] mt-1 ${dark ? 'text-slate-400' : 'text-slate-600'}`}>{result.metrics?.ai_verdict || result.ai_verdict || 'Code analyzed successfully'}</p>
              </div>
            </div>

            <div className="space-y-2 text-xs">
              <div className={`flex justify-between p-2.5 rounded-lg border ${dark ? 'bg-slate-800/40 border-slate-800' : 'bg-slate-50 border-slate-200'}`}>
                <span className={dark ? 'text-slate-300' : 'text-slate-600'}>Quality Score</span>
                <span className="text-emerald-500 font-bold">{result.quality_score ?? '—'}/100</span>
              </div>
              {result.readability_score != null && (
                <div className={`flex justify-between p-2.5 rounded-lg border ${dark ? 'bg-slate-800/40 border-slate-800' : 'bg-slate-50 border-slate-200'}`}>
                  <span className={dark ? 'text-slate-300' : 'text-slate-600'}>Maintainability</span>
                  <span className="text-indigo-500 font-bold">{result.readability_score}/100</span>
                </div>
              )}
            </div>

            {(result.issues || []).length > 0 && (
              <div className="space-y-1.5 pt-1">
                <h4 className={`text-xs font-bold ${dark ? 'text-slate-300' : 'text-slate-800'}`}>Potential Code Smells</h4>
                <ul className="list-disc ml-4 text-[11px] text-slate-500 space-y-1">
                  {(result.issues || []).map((iss, k) => <li key={k}>{iss}</li>)}
                </ul>
              </div>
            )}

            <div className="flex flex-col gap-2 pt-2">
              <button
                onClick={() => onNavigate('rewriter')}
                className="w-full py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-bold text-xs shadow-md shadow-indigo-600/20 border border-indigo-400/40"
              >
                Code Transformer & Explainer
              </button>
              <button
                onClick={() => onNavigate('verification')}
                className="w-full py-2.5 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 text-white font-bold text-xs shadow-md shadow-emerald-600/20 border border-emerald-400/40"
              >
                Generate Code Challenge
              </button>
              <button
                onClick={() => onNavigate('bug-finder')}
                className="w-full py-2.5 rounded-xl bg-gradient-to-r from-amber-600 to-orange-600 text-white font-bold text-xs shadow-md shadow-amber-600/20 border border-amber-400/40"
              >
                Inspect Bugs & Auto-Fix
              </button>
            </div>
          </motion.div>
        ) : (
          <div className={`lg:col-span-5 rounded-2xl border p-5 space-y-5 flex items-center justify-center text-center ${
            dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
          }`}>
            <div className="space-y-2">
              <Code2 className="w-8 h-8 text-slate-400 mx-auto opacity-40" />
              <p className="text-xs text-slate-400 font-medium">Submit code to see quality and AI analytics</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

/* =====================================================================
   6. KNOWLEDGE REWRITER MODULE COMPONENT (WITH BORDERED TABS)
   ===================================================================== */
function KnowledgeRewriterModule({ onNavigate, sharedAnalysis, sharedContent, setSharedAnalysis, setSharedContent } = {}) {
  const { dark } = useTheme();
  const [contentType, setContentType] = useState(sharedAnalysis?.input_type === 'code' ? 'code' : 'text');
  const [viewMode, setViewMode] = useState('side-by-side'); // 'side-by-side' | 'rewritten'
  const [original, setOriginal] = useState(
    sharedContent || 'Artificial intelligence is an extensive branch of computer science focused on building smart machines capable of performing tasks typically requiring human cognition.'
  );
  const [rewritten, setRewritten] = useState('');
  const [loading, setLoading] = useState(false);
  const [transResult, setTransResult] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    if (sharedContent && !original) {
      setOriginal(sharedContent);
    }
  }, [sharedContent]);

  const handleRewrite = async () => {
    if (!original.trim()) return;
    setLoading(true);
    setError('');
    try {
      let analysisId = sharedAnalysis?.analysis_id;
      const canReuse =
        analysisId &&
        sharedAnalysis?.input_type === contentType &&
        (!sharedContent || original.trim() === sharedContent.trim());

      if (!canReuse) {
        const trimmed = original.trim();
        if (contentType === 'code') {
          let language = 'python';
          try {
            const { data: detection } = await api.post('/api/analyze/detect', { content: original });
            if (detection?.language) language = detection.language;
          } catch {
            /* fall back to python */
          }
          const { data: analysis } = await api.post('/api/analyze/code', {
            code: original,
            language,
          });
          analysisId = analysis.analysis_id;
          if (setSharedAnalysis) setSharedAnalysis(analysis);
        } else {
          const { data: analysis } = await api.post('/api/analyze/text', {
            content: original,
            title: trimmed.slice(0, 80),
          });
          analysisId = analysis.analysis_id;
          if (setSharedAnalysis) setSharedAnalysis(analysis);
          if (setSharedContent) setSharedContent(original);
        }
      }

      const endpoint = contentType === 'code' ? '/api/transform/code' : '/api/transform/text';
      const { data } = await api.post(endpoint, { analysis_id: analysisId });
      setTransResult(data);
      setRewritten(data.transformed_content || data.transformed_code || '');
    } catch (e) {
      setError(errMsg(e, 'Could not rewrite this content. Please try again.'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className={`text-2xl font-black ${dark ? 'text-white' : 'text-slate-900'}`}>Knowledge Rewriter</h1>
        <p className={`text-xs ${dark ? 'text-slate-400' : 'text-slate-600'} mt-1 font-medium`}>
          Transform complex content into clear explanations and optimize source-code clarity.
        </p>
      </div>

      {/* Bordered Tab Navigation Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className={`inline-flex items-center gap-1.5 p-1.5 rounded-xl border shadow-inner ${
          dark ? 'border-slate-800 bg-slate-950/70' : 'border-slate-200 bg-slate-100/90'
        }`}>
          <motion.button
            whileTap={{ scale: 0.97 }}
            onClick={() => setContentType('text')}
            className={`px-3 sm:px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all whitespace-nowrap ${
              contentType === 'text'
                ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
                : dark
                ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
                : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
            }`}
          >
            <FileText className="w-3.5 h-3.5" />
            Text Rewriting
          </motion.button>
          <motion.button
            whileTap={{ scale: 0.97 }}
            onClick={() => setContentType('code')}
            className={`px-3 sm:px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all whitespace-nowrap ${
              contentType === 'code'
                ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
                : dark
                ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
                : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
            }`}
          >
            <Code2 className="w-3.5 h-3.5" />
            Code Transformation
          </motion.button>
        </div>

        <div className={`inline-flex items-center gap-1 p-1 rounded-xl border shadow-inner ${
          dark ? 'border-slate-800 bg-slate-950/70' : 'border-slate-200 bg-slate-100/90'
        }`}>
          <button
            onClick={() => setViewMode('side-by-side')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition ${
              viewMode === 'side-by-side'
                ? 'border-indigo-500 bg-indigo-600 text-white'
                : dark ? 'border-transparent text-slate-400 hover:text-white' : 'border-transparent text-slate-600 hover:text-slate-900'
            }`}
          >
            Side by Side
          </button>
          <button
            onClick={() => setViewMode('rewritten')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition ${
              viewMode === 'rewritten'
                ? 'border-indigo-500 bg-indigo-600 text-white'
                : dark ? 'border-transparent text-slate-400 hover:text-white' : 'border-transparent text-slate-600 hover:text-slate-900'
            }`}
          >
            Rewritten Only
          </button>
        </div>
      </div>

      {/* Dual Editor Grid */}
      <div className={`grid gap-6 ${viewMode === 'side-by-side' ? 'lg:grid-cols-2' : 'grid-cols-1'}`}>
        {/* Original Content Box */}
        {viewMode === 'side-by-side' && (
          <div className={`rounded-2xl border p-5 space-y-3 ${
            dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
          }`}>
            <div className="flex justify-between items-center border-b pb-3" style={{ borderColor: dark ? 'rgba(51, 65, 85, 0.5)' : '#e2e8f0' }}>
              <h3 className={`text-xs font-bold ${dark ? 'text-slate-200' : 'text-slate-800'}`}>Original Input</h3>
              <span className="text-[10px] text-slate-500 font-mono">{original.length} chars</span>
            </div>
            <textarea
              value={original}
              onChange={(e) => setOriginal(e.target.value)}
              rows={8}
              className={`w-full p-3.5 rounded-xl border text-xs font-mono transition resize-none leading-relaxed focus:outline-none focus:border-indigo-500 ${
                dark ? 'bg-[#0b101e] border-slate-800 text-slate-200' : 'bg-slate-50 border-slate-200 text-slate-900'
              }`}
            />
          </div>
        )}

        {/* Rewritten Content Box */}
        <div className={`rounded-2xl border p-5 space-y-3 ${
          dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
        }`}>
          <div className="flex justify-between items-center border-b pb-3" style={{ borderColor: dark ? 'rgba(51, 65, 85, 0.5)' : '#e2e8f0' }}>
            <h3 className={`text-xs font-bold ${dark ? 'text-slate-200' : 'text-slate-800'}`}>Rewritten Output</h3>
            <span className="text-[10px] text-slate-500 font-mono">{rewritten.length} chars</span>
          </div>
          <textarea
            value={rewritten}
            onChange={(e) => setRewritten(e.target.value)}
            rows={8}
            placeholder="Rewritten content with improved clarity and reduced AI-patterns will appear here..."
            className={`w-full p-3.5 rounded-xl border text-xs font-mono transition resize-none leading-relaxed focus:outline-none focus:border-indigo-500 ${
              dark ? 'bg-[#0b101e] border-slate-800 text-slate-200' : 'bg-slate-50 border-slate-200 text-slate-900'
            }`}
          />
        </div>
      </div>

      <div className="flex flex-wrap gap-3 items-center">
        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={handleRewrite}
          disabled={loading || !original.trim()}
          className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-bold text-xs shadow-lg shadow-indigo-600/30 border border-indigo-400/40 hover:scale-105 active:scale-95 transition disabled:opacity-50 flex items-center gap-2"
        >
          {loading ? (
            <>
              <RefreshCw className="w-3.5 h-3.5 animate-spin" />
              Transforming...
            </>
          ) : (
            'Transform & Rewrite'
          )}
        </motion.button>
        <button
          onClick={() => onNavigate('text-analysis')}
          className={`px-5 py-2.5 rounded-xl border text-xs font-semibold transition ${
            dark ? 'bg-slate-800 border-slate-700 text-slate-200 hover:bg-slate-700' : 'bg-slate-100 border-slate-300 text-slate-700 hover:bg-slate-200'
          }`}
        >
          Back to Analysis
        </button>
        {error && <p className="text-red-500 text-xs font-semibold w-full">{error}</p>}
      </div>

      {/* Rewriting Result Comparison Bar */}
      {(transResult || rewritten) && (
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          className={`rounded-2xl border p-5 flex flex-col sm:flex-row items-center justify-between gap-4 ${
            dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
          }`}
        >
          <div className="flex items-center gap-4">
            <div className="w-14 h-14 rounded-full border-4 border-emerald-500/30 border-t-emerald-500 flex items-center justify-center shrink-0">
              <span className="text-sm font-black text-emerald-500">{transResult?.comparison?.score_deltas?.ai_likelihood?.after ?? '≤25%'}</span>
            </div>
            <div>
              <h4 className={`text-xs font-bold ${dark ? 'text-white' : 'text-slate-900'}`}>Target AI-Likelihood Reduced</h4>
              <p className={`text-[11px] ${dark ? 'text-slate-400' : 'text-slate-600'}`}>Content converted to direct, human-oriented explanation.</p>
            </div>
          </div>

          <div className="flex gap-2">
            <button
              onClick={() => {
                const blob = new Blob([rewritten], { type: 'text/plain' });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'rewritten_nexus.txt';
                a.click();
                URL.revokeObjectURL(url);
              }}
              className={`px-4 py-2 rounded-xl border text-xs font-semibold flex items-center gap-1.5 transition ${
                dark ? 'bg-slate-800 border-slate-700 text-slate-200 hover:bg-slate-700' : 'bg-slate-100 border-slate-300 text-slate-700 hover:bg-slate-200'
              }`}
            >
              <Download className="w-3.5 h-3.5" /> Download
            </button>
            <button
              onClick={() => onNavigate('verification')}
              className="px-4 py-2 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 text-white text-xs font-bold shadow-md shadow-emerald-600/20 border border-emerald-400/40 transition"
            >
              Verify Knowledge →
            </button>
          </div>
        </motion.div>
      )}
    </div>
  );
}

/* =====================================================================
   7. VERIFICATION MODULE COMPONENT (WITH STEP/QUESTION TABS)
   ===================================================================== */
function VerificationModule({ sharedAnalysis } = {}) {
  const { dark } = useTheme();
  const [analysisId, setAnalysisId] = useState(sharedAnalysis?.analysis_id || '');
  const [test, setTest] = useState(null);
  const [activeQ, setActiveQ] = useState(0);
  const [answers, setAnswers] = useState({});
  const [attempt, setAttempt] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (sharedAnalysis?.analysis_id) {
      setAnalysisId(sharedAnalysis.analysis_id);
    }
  }, [sharedAnalysis]);

  // If opened directly from the sidebar, pre-fill with the latest analysis.
  useEffect(() => {
    if (sharedAnalysis?.analysis_id) return;
    let cancelled = false;
    api.get('/api/history', { params: { page: 1, page_size: 1 } })
      .then(({ data }) => {
        const latest = data?.items?.[0];
        if (!cancelled && latest?.analysis_id) {
          setAnalysisId((prev) => prev || latest.analysis_id);
        }
      })
      .catch(() => {});
    return () => { cancelled = true; };
  }, [sharedAnalysis?.analysis_id]);

  const generate = async () => {
    if (!analysisId) return;
    setLoading(true);
    setError('');
    setAttempt(null);
    setTest(null);
    setActiveQ(0);
    try {
      const { data } = await api.post('/api/verify/generate', {
        analysis_id: analysisId,
        num_questions: 5,
      });
      setTest(data);
      setAnswers({});
    } catch (e) {
      setError(errMsg(e, 'Could not generate test'));
    } finally {
      setLoading(false);
    }
  };

  const submit = async () => {
    if (!test) return;
    setLoading(true);
    setError('');
    try {
      const payload = {
        test_id: test.test_id,
        answers: Object.entries(answers).map(([question_id, answer]) => ({ question_id, answer })),
      };
      const { data } = await api.post('/api/verify/submit', payload);
      setAttempt(data);
    } catch (e) {
      setError(errMsg(e, 'Submit failed'));
    } finally {
      setLoading(false);
    }
  };

  const currentQuestion = test?.questions?.[activeQ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className={`text-2xl font-black ${dark ? 'text-white' : 'text-slate-900'}`}>Knowledge Verification</h1>
        <p className={`text-xs ${dark ? 'text-slate-400' : 'text-slate-600'} mt-1 font-medium`}>
          Generate conceptual questions and coding challenges to verify your understanding of submitted material.
        </p>
      </div>

      <div className="flex gap-2.5 flex-wrap items-center">
        <input
          value={analysisId}
          onChange={(e) => setAnalysisId(e.target.value)}
          placeholder="analysis_id (auto-filled from analysis)"
          className={`w-full sm:w-auto sm:min-w-[320px] px-3.5 py-2.5 rounded-xl border text-xs font-mono transition focus:outline-none focus:border-indigo-500 ${
            dark ? 'bg-slate-900 border-slate-800 text-slate-200' : 'bg-white border-slate-200 text-slate-800 shadow-sm'
          }`}
        />
        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={generate}
          disabled={loading || !analysisId}
          className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 text-white text-xs font-bold border border-indigo-400/40 shadow-lg shadow-indigo-600/25 disabled:opacity-50 transition"
        >
          {loading ? 'Generating Test...' : 'Generate Questions'}
        </motion.button>
      </div>
      <p className="text-[11px] text-slate-500">
        Auto-filled with your most recent analysis. You can also paste any analysis ID from your History.
      </p>
      {error && <p className="text-red-500 text-xs font-semibold">{error}</p>}

      {test && !attempt && (
        <div className="grid lg:grid-cols-12 gap-6">
          {/* Main Question Card with Question Step Tabs */}
          <div className={`lg:col-span-8 rounded-2xl border p-6 space-y-6 ${
            dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
          }`}>
            {/* Bordered Question Step Tabs */}
            <div className={`flex items-center gap-2 p-1.5 rounded-xl border shadow-inner overflow-x-auto ${
              dark ? 'border-slate-800 bg-slate-950/70' : 'border-slate-200 bg-slate-100/90'
            }`}>
              {test.questions.map((q, idx) => {
                const isAnswered = answers[q.question_id] !== undefined;
                const isCurrent = activeQ === idx;
                return (
                  <button
                    key={q.question_id}
                    onClick={() => setActiveQ(idx)}
                    className={`px-3.5 py-1.5 rounded-lg text-xs font-bold border transition-all flex items-center gap-1.5 ${
                      isCurrent
                        ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
                        : isAnswered
                        ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-600 dark:text-emerald-400'
                        : dark
                        ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
                        : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
                    }`}
                  >
                    <span>Q{idx + 1}</span>
                    {isAnswered && <Check className="w-3 h-3 text-emerald-500" />}
                  </button>
                );
              })}
            </div>

            {/* Active Question Content */}
            {currentQuestion && (
              <div className="space-y-4">
                <div>
                  <span className="text-[11px] font-bold text-indigo-500 uppercase tracking-wider">
                    Question {activeQ + 1} of {test.questions.length}
                  </span>
                  <h2 className={`text-base font-extrabold mt-2 leading-relaxed ${dark ? 'text-white' : 'text-slate-900'}`}>
                    {currentQuestion.question}
                  </h2>
                </div>

                {currentQuestion.type === 'mcq' && (
                  <div className="space-y-3">
                    {(currentQuestion.options || []).map((opt, i) => (
                      <button
                        key={i}
                        onClick={() => setAnswers({ ...answers, [currentQuestion.question_id]: String(i) })}
                        className={`w-full p-4 rounded-xl text-xs font-semibold text-left transition flex items-center justify-between border ${
                          answers[currentQuestion.question_id] === String(i)
                            ? 'bg-indigo-600/20 border-indigo-500 text-indigo-500 dark:text-indigo-300 font-bold shadow-sm'
                            : dark
                            ? 'bg-[#0b101e] border-slate-800 text-slate-300 hover:border-slate-700'
                            : 'bg-slate-50 border-slate-200 text-slate-700 hover:border-slate-300'
                        }`}
                      >
                        <span>{String.fromCharCode(65 + i)}. {opt}</span>
                        {answers[currentQuestion.question_id] === String(i) && <Check className="w-4 h-4 text-indigo-500" />}
                      </button>
                    ))}
                  </div>
                )}

                {currentQuestion.type === 'true_false' && (
                  <div className="flex gap-3">
                    {['true', 'false'].map((v) => (
                      <button
                        key={v}
                        onClick={() => setAnswers({ ...answers, [currentQuestion.question_id]: v })}
                        className={`px-6 py-2.5 rounded-xl text-xs font-bold border transition ${
                          answers[currentQuestion.question_id] === v
                            ? 'bg-indigo-600 text-white border-indigo-400'
                            : dark ? 'bg-[#0b101e] border-slate-800 text-slate-300' : 'bg-slate-50 border-slate-200 text-slate-700'
                        }`}
                      >
                        {v.toUpperCase()}
                      </button>
                    ))}
                  </div>
                )}

                {currentQuestion.type === 'short' && (
                  <textarea
                    value={answers[currentQuestion.question_id] || ''}
                    onChange={(e) => setAnswers({ ...answers, [currentQuestion.question_id]: e.target.value })}
                    className={`w-full p-3.5 rounded-xl border text-xs focus:outline-none focus:border-indigo-500 ${
                      dark ? 'bg-[#0b101e] border-slate-800 text-slate-200' : 'bg-slate-50 border-slate-200 text-slate-800'
                    }`}
                    rows={4}
                    placeholder="Type your explanation or answer here..."
                  />
                )}
              </div>
            )}

            <div className={`flex justify-between items-center pt-4 border-t ${dark ? 'border-slate-800' : 'border-slate-200'}`}>
              <button
                disabled={activeQ === 0}
                onClick={() => setActiveQ(activeQ - 1)}
                className={`px-4 py-2 rounded-xl text-xs font-bold border transition ${
                  dark ? 'bg-slate-800 border-slate-700 text-slate-300 disabled:opacity-40' : 'bg-slate-100 border-slate-300 text-slate-700 disabled:opacity-40'
                }`}
              >
                Previous
              </button>

              {activeQ < test.questions.length - 1 ? (
                <button
                  onClick={() => setActiveQ(activeQ + 1)}
                  className="px-4 py-2 rounded-xl bg-indigo-600 text-white text-xs font-bold hover:bg-indigo-500 transition"
                >
                  Next Question →
                </button>
              ) : (
                <button
                  onClick={submit}
                  disabled={loading}
                  className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 text-white font-bold text-xs shadow-lg shadow-emerald-600/30 border border-emerald-400/40 hover:scale-105 active:scale-95 transition disabled:opacity-50"
                >
                  {loading ? 'Submitting...' : 'Submit All Answers'}
                </button>
              )}
            </div>
          </div>

          {/* Verification Progress Card */}
          <div className={`lg:col-span-4 rounded-2xl border p-6 space-y-5 ${
            dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
          }`}>
            <h3 className={`text-sm font-bold ${dark ? 'text-white' : 'text-slate-900'}`}>Verification Progress</h3>
            <div className="space-y-2">
              <div className="flex justify-between text-xs text-slate-500 font-semibold">
                <span>Answered</span>
                <span>{Object.keys(answers).length} / {test.questions.length}</span>
              </div>
              <div className={`h-2.5 rounded-full overflow-hidden ${dark ? 'bg-slate-800' : 'bg-slate-200'}`}>
                <div
                  className="h-full bg-gradient-to-r from-indigo-500 to-purple-500 rounded-full transition-all duration-300"
                  style={{ width: `${(Object.keys(answers).length / Math.max(1, test.questions.length)) * 100}%` }}
                />
              </div>
            </div>
          </div>
        </div>
      )}

      {attempt && (
        <motion.div
          initial={{ opacity: 0, scale: 0.98 }}
          animate={{ opacity: 1, scale: 1 }}
          className={`rounded-2xl border p-6 space-y-4 ${
            dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
          }`}
        >
          <div className="flex items-center justify-between border-b pb-3" style={{ borderColor: dark ? 'rgba(51, 65, 85, 0.5)' : '#e2e8f0' }}>
            <h2 className={`text-xl font-extrabold ${dark ? 'text-white' : 'text-slate-900'}`}>
              Verification Score: <span className="text-emerald-500">{attempt.score}/100</span>
            </h2>
            <span className="px-3 py-1 rounded-lg bg-emerald-500/20 text-emerald-500 text-xs font-bold border border-emerald-500/30">
              Verified
            </span>
          </div>

          <div className="space-y-3">
            {(attempt.results || []).map((r, idx) => (
              <div key={r.question_id || idx} className={`p-3 rounded-xl border text-xs space-y-1 ${
                dark ? 'bg-[#0b101e] border-slate-800' : 'bg-slate-50 border-slate-200'
              }`}>
                <p className={`font-bold ${r.score >= 0.5 ? 'text-emerald-500' : 'text-red-500'}`}>
                  {r.score >= 0.5 ? '✓ Correct' : '✗ Incorrect'}: {r.explanation}
                </p>
                <p className="text-slate-500">Your answer: {r.user_answer || '(no answer)'}</p>
                {r.feedback && <p className="text-indigo-400">{r.feedback}</p>}
              </div>
            ))}
          </div>

          <button
            onClick={() => { setAttempt(null); setTest(null); }}
            className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-bold text-xs shadow-md shadow-indigo-600/25 border border-indigo-400/40"
          >
            Take Another Challenge
          </button>
        </motion.div>
      )}
    </div>
  );
}

/* =====================================================================
   8. BUG FINDER MODULE COMPONENT (WITH BORDERED TABS)
   ===================================================================== */
function BugFinderModule({ sharedAnalysis, sharedContent, setSharedAnalysis, setSharedContent } = {}) {
  const { dark } = useTheme();
  const [bugTab, setBugTab] = useState('editor');
  const [code, setCode] = useState(sharedContent || `function getUserData(user) {\n    if (user) {\n        return user.name;\n    }\n    return null;\n}`);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const findAndFix = async () => {
    if (!code.trim()) return;
    setLoading(true);
    setError('');
    setResult(null);
    try {
      let analysisId = sharedAnalysis?.analysis_id;
      const canReuse =
        analysisId &&
        sharedAnalysis?.input_type === 'code' &&
        (!sharedContent || code.trim() === sharedContent.trim());

      if (!canReuse) {
        let language = 'python';
        try {
          const { data: detection } = await api.post('/api/analyze/detect', { content: code });
          if (detection?.language) language = detection.language;
        } catch {
          /* fall back to python */
        }
        const { data: analysis } = await api.post('/api/analyze/code', {
          code,
          language,
        });
        analysisId = analysis.analysis_id;
        if (setSharedAnalysis) setSharedAnalysis(analysis);
        if (setSharedContent) setSharedContent(code);
      }

      const { data } = await api.post('/api/transform/code', { analysis_id: analysisId });
      setResult(data);
    } catch (e) {
      setError(errMsg ? errMsg(e, 'Bug scan failed') : 'Bug scan failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className={`text-2xl font-black ${dark ? 'text-white' : 'text-slate-900'}`}>Bug Finder & Auto-Fix</h1>
        <p className={`text-xs ${dark ? 'text-slate-400' : 'text-slate-600'} mt-1 font-medium`}>
          Detect syntax errors, security flaws, edge cases, and apply refactored solutions.
        </p>
      </div>

      {/* Bordered Tab Switcher */}
      <div className={`inline-flex items-center gap-1.5 p-1 rounded-xl border shadow-inner ${
        dark ? 'border-slate-800 bg-slate-950/70' : 'border-slate-200 bg-slate-100/90'
      }`}>
        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={() => setBugTab('editor')}
          className={`px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all ${
            bugTab === 'editor'
              ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
              : dark
              ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
              : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
          }`}
        >
          <Code2 className="w-3.5 h-3.5" />
          Code Editor
        </motion.button>
        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={() => setBugTab('upload')}
          className={`px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all ${
            bugTab === 'upload'
              ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
              : dark
              ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
              : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
          }`}
        >
          <UploadCloud className="w-3.5 h-3.5" />
          Upload Script
        </motion.button>
      </div>

      <div className="grid lg:grid-cols-12 gap-6">
        <div className={`lg:col-span-7 rounded-2xl border p-5 space-y-4 ${
          dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
        }`}>
          <textarea
            value={code}
            onChange={(e) => setCode(e.target.value)}
            rows={12}
            className={`w-full p-4 rounded-xl border text-xs font-mono leading-relaxed focus:outline-none focus:border-indigo-500 ${
              dark ? 'bg-[#090d16] border-slate-800 text-slate-200' : 'bg-slate-50 border-slate-200 text-slate-900'
            }`}
          />
          <button
            onClick={findAndFix}
            disabled={loading || !code.trim()}
            className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-bold text-xs shadow-lg shadow-indigo-600/30 border border-indigo-400/40 hover:scale-105 active:scale-95 transition disabled:opacity-50"
          >
            {loading ? 'Analyzing...' : 'Find & Fix Bugs'}
          </button>
          {error && <p className="text-red-500 text-xs">{error}</p>}
        </div>

        <div className={`lg:col-span-5 rounded-2xl border p-5 space-y-4 ${
          dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
        }`}>
          <h3 className={`text-sm font-bold ${dark ? 'text-white' : 'text-slate-900'}`}>Analysis / Auto-Fixes</h3>
          {result ? (
            <div className="space-y-3">
              <pre className={`whitespace-pre-wrap text-xs p-3.5 rounded-xl border max-h-80 overflow-auto font-mono ${
                dark ? 'bg-[#090d16] border-slate-800 text-slate-200' : 'bg-slate-50 border-slate-200 text-slate-900'
              }`}>
                {result.transformed_content}
              </pre>
              {(result.changes_or_fixes || []).length > 0 && (
                <ul className="list-disc ml-5 text-xs text-slate-500 space-y-1">
                  {(result.changes_or_fixes || []).map((f, k) => <li key={k}>{f}</li>)}
                </ul>
              )}
              {result.explanation && <p className="text-xs text-slate-500"><b>Explanation:</b> {result.explanation}</p>}
            </div>
          ) : (
            <p className="text-xs text-slate-400">Run "Find & Fix Bugs" to display automated refactoring suggestions.</p>
          )}
        </div>
      </div>
    </div>
  );
}

/* =====================================================================
   9. ADMIN PANEL MODULE COMPONENT (WITH BORDERED TABS)
   ===================================================================== */
const ADMIN_PAGE_SIZE = 15;
const adminDate = (v) => (v ? new Date(v).toLocaleString() : '—');

function AdminModule() {
  const { dark } = useTheme();
  const { user: authUser } = useAuth();
  const [adminTab, setAdminTab] = useState('overview');

  const [stats, setStats] = useState(null);
  const [statsLoading, setStatsLoading] = useState(false);
  const [statsErr, setStatsErr] = useState('');

  const [users, setUsers] = useState([]);
  const [usersPage, setUsersPage] = useState(1);
  const [usersLoading, setUsersLoading] = useState(false);
  const [usersErr, setUsersErr] = useState('');
  const [statusBusy, setStatusBusy] = useState(null);
  const [statusErr, setStatusErr] = useState('');

  const [logs, setLogs] = useState([]);
  const [logsPage, setLogsPage] = useState(1);
  const [logsLoading, setLogsLoading] = useState(false);
  const [logsErr, setLogsErr] = useState('');

  const loadStats = async () => {
    setStatsLoading(true);
    setStatsErr('');
    try {
      const { data } = await api.get('/api/admin/stats');
      setStats(data);
    } catch (e) {
      setStatsErr(errMsg(e, 'Could not load system metrics'));
    } finally {
      setStatsLoading(false);
    }
  };

  const loadUsers = async (p = 1) => {
    setUsersLoading(true);
    setUsersErr('');
    try {
      const { data } = await api.get('/api/admin/users', {
        params: { page: p, page_size: ADMIN_PAGE_SIZE },
      });
      setUsers(data || []);
      setUsersPage(p);
    } catch (e) {
      setUsersErr(errMsg(e, 'Could not load user directory'));
    } finally {
      setUsersLoading(false);
    }
  };

  const loadLogs = async (p = 1) => {
    setLogsLoading(true);
    setLogsErr('');
    try {
      const { data } = await api.get('/api/admin/audit-logs', {
        params: { page: p, page_size: ADMIN_PAGE_SIZE },
      });
      setLogs(data || []);
      setLogsPage(p);
    } catch (e) {
      setLogsErr(errMsg(e, 'Could not load audit logs'));
    } finally {
      setLogsLoading(false);
    }
  };

  useEffect(() => {
    if (adminTab === 'overview') loadStats();
    else if (adminTab === 'users') loadUsers(1);
    else if (adminTab === 'logs') loadLogs(1);
  }, [adminTab]);

  const toggleUserStatus = async (u) => {
    const next = u.status === 'active' ? 'blocked' : 'active';
    setStatusBusy(u.id);
    setStatusErr('');
    try {
      await api.patch(`/api/admin/users/${u.id}/status`, { status: next });
      setUsers((prev) => prev.map((x) => (x.id === u.id ? { ...x, status: next } : x)));
    } catch (e) {
      setStatusErr(errMsg(e, 'Could not update user status'));
    } finally {
      setStatusBusy(null);
    }
  };

  const cardClass = `rounded-2xl border p-5 ${dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'}`;
  const mutedText = dark ? 'text-slate-400' : 'text-slate-500';
  const bodyText = dark ? 'text-slate-200' : 'text-slate-800';
  const rowHover = dark ? 'hover:bg-slate-800/30' : 'hover:bg-slate-50';
  const borderColor = dark ? 'border-slate-800' : 'border-slate-200';
  const refreshBtn = 'text-xs text-indigo-500 font-bold hover:underline';

  const statCards = stats ? [
    { title: 'Total Users', count: stats.total_users, color: 'from-blue-600 to-indigo-600' },
    { title: 'Active Users', count: stats.active_users, color: 'from-emerald-500 to-teal-600' },
    { title: 'Blocked Users', count: stats.blocked_users, color: 'from-orange-500 to-red-600' },
    { title: 'Total Logins', count: stats.total_logins, color: 'from-purple-600 to-pink-600' },
    { title: 'Total Analyses', count: stats.total_analyses, color: 'from-cyan-500 to-blue-600' },
    { title: 'Rewrites Done', count: stats.total_transformations, color: 'from-indigo-500 to-violet-600' },
    { title: 'Verification Tests', count: stats.total_verification_tests, color: 'from-amber-500 to-orange-600' },
    { title: 'Avg Understanding', count: stats.avg_understanding_score ?? '—', color: 'from-fuchsia-500 to-rose-600' },
  ] : [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className={`text-2xl font-black ${dark ? 'text-white' : 'text-slate-900'}`}>Admin Operations Dashboard</h1>
        <p className={`text-xs ${dark ? 'text-slate-400' : 'text-slate-600'} mt-1 font-medium`}>
          System telemetry, user role governance, and audit analytics.
        </p>
      </div>

      {/* Bordered Tab Switcher */}
      <div className={`inline-flex items-center gap-1.5 p-1 rounded-xl border shadow-inner ${
        dark ? 'border-slate-800 bg-slate-950/70' : 'border-slate-200 bg-slate-100/90'
      }`}>
        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={() => setAdminTab('overview')}
          className={`px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all ${
            adminTab === 'overview'
              ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
              : dark
              ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
              : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
          }`}
        >
          <BarChart3 className="w-3.5 h-3.5" />
          Overview & Metrics
        </motion.button>
        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={() => setAdminTab('users')}
          className={`px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all ${
            adminTab === 'users'
              ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
              : dark
              ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
              : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
          }`}
        >
          <Users className="w-3.5 h-3.5" />
          User Directory
        </motion.button>
        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={() => setAdminTab('logs')}
          className={`px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all ${
            adminTab === 'logs'
              ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
              : dark
              ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
              : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
          }`}
        >
          <ScrollText className="w-3.5 h-3.5" />
          Audit Logs
        </motion.button>
      </div>

      {adminTab === 'overview' && (
        <div className="space-y-6">
          {statsErr && <p className="text-red-500 text-xs font-semibold">{statsErr}</p>}
          {statsLoading && !stats && <p className={`text-xs ${mutedText}`}>Loading system metrics...</p>}

          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {statCards.map((s) => (
              <div key={s.title} className={`p-5 rounded-2xl bg-gradient-to-br ${s.color} text-white shadow-lg border border-white/20`}>
                <p className="text-xs text-white/80 font-semibold">{s.title}</p>
                <h2 className="text-3xl font-black mt-2">{s.count}</h2>
              </div>
            ))}
          </div>

          {stats && (
            <>
              <div className="grid lg:grid-cols-2 gap-4">
                <div className={cardClass}>
                  <div className="flex items-center justify-between mb-4">
                    <h3 className={`text-sm font-bold ${dark ? 'text-white' : 'text-slate-900'}`}>Analyses per Day (Last 7 Days)</h3>
                    <button onClick={loadStats} className={refreshBtn}>Refresh</button>
                  </div>
                  {stats.analyses_per_day.length === 0 ? (
                    <p className={`text-xs text-center py-12 ${mutedText}`}>No analyses in the last 7 days.</p>
                  ) : (
                    <ResponsiveContainer width="100%" height={220}>
                      <BarChart data={stats.analyses_per_day}>
                        <XAxis dataKey="date" tick={{ fontSize: 10, fill: dark ? '#94a3b8' : '#64748b' }} />
                        <YAxis allowDecimals={false} tick={{ fontSize: 10, fill: dark ? '#94a3b8' : '#64748b' }} />
                        <Tooltip
                          contentStyle={{
                            backgroundColor: dark ? '#0f172a' : '#ffffff',
                            border: dark ? '1px solid #334155' : '1px solid #e2e8f0',
                            borderRadius: 12,
                            fontSize: 12,
                          }}
                        />
                        <Bar dataKey="count" fill="#6366f1" radius={[6, 6, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  )}
                </div>

                <div className={cardClass}>
                  <h3 className={`text-sm font-bold mb-4 ${dark ? 'text-white' : 'text-slate-900'}`}>Text vs Code Analyses</h3>
                  <ResponsiveContainer width="100%" height={220}>
                    <PieChart>
                      <Pie
                        data={[
                          { name: 'Text', value: stats.text_analyses },
                          { name: 'Code', value: stats.code_analyses },
                        ]}
                        dataKey="value"
                        nameKey="name"
                        outerRadius={70}
                        label
                      >
                        <Cell fill="#6366f1" />
                        <Cell fill="#22c55e" />
                      </Pie>
                      <Tooltip
                        contentStyle={{
                          backgroundColor: dark ? '#0f172a' : '#ffffff',
                          border: dark ? '1px solid #334155' : '1px solid #e2e8f0',
                          borderRadius: 12,
                          fontSize: 12,
                        }}
                      />
                      <Legend wrapperStyle={{ fontSize: 11 }} />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className={`${cardClass} space-y-4`}>
                <div className="flex items-center justify-between">
                  <h3 className={`text-sm font-bold ${dark ? 'text-white' : 'text-slate-900'}`}>Recent Activity</h3>
                  <button onClick={() => setAdminTab('logs')} className={refreshBtn}>View all logs →</button>
                </div>
                {stats.recent_activity.length === 0 ? (
                  <p className={`text-xs text-center py-6 ${mutedText}`}>No activity recorded yet.</p>
                ) : (
                  <div className={`divide-y ${dark ? 'divide-slate-800' : 'divide-slate-200'}`}>
                    {stats.recent_activity.map((a) => (
                      <div key={a.id} className="py-2.5 flex items-start justify-between gap-3 text-xs">
                        <div className="min-w-0">
                          <p className={`font-bold ${bodyText}`}>{activityLabel(a.action)}</p>
                          <p className={`text-[10px] ${mutedText} truncate`}>
                            {a.user_email || a.user_id}
                          </p>
                        </div>
                        <span className={`text-[10px] ${mutedText} shrink-0`}>{adminDate(a.timestamp)}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      )}

      {adminTab === 'users' && (
        <div className={`${cardClass} space-y-4`}>
          <div className="flex items-center justify-between">
            <div>
              <h3 className={`text-sm font-bold ${dark ? 'text-white' : 'text-slate-900'}`}>Registered Users</h3>
              <p className={`text-[11px] ${mutedText}`}>Blocked users cannot sign in or use analyses.</p>
            </div>
            <button onClick={() => loadUsers(usersPage)} className={refreshBtn}>Refresh</button>
          </div>

          {usersErr && <p className="text-red-500 text-xs font-semibold">{usersErr}</p>}
          {statusErr && <p className="text-red-500 text-xs font-semibold">{statusErr}</p>}
          {usersLoading && <p className={`text-xs text-center py-6 ${mutedText}`}>Loading users...</p>}
          {!usersLoading && users.length === 0 && !usersErr && (
            <p className={`text-xs text-center py-6 ${mutedText}`}>No users found.</p>
          )}

          {!usersLoading && users.length > 0 && (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className={`border-b ${borderColor} ${mutedText}`}>
                    <th className="pb-3 font-semibold">User</th>
                    <th className="pb-3 font-semibold">Email</th>
                    <th className="pb-3 font-semibold">Role</th>
                    <th className="pb-3 font-semibold">Status</th>
                    <th className="pb-3 font-semibold">Analyses</th>
                    <th className="pb-3 font-semibold">Joined</th>
                    <th className="pb-3 font-semibold">Last Login</th>
                    <th className="pb-3 font-semibold text-right">Action</th>
                  </tr>
                </thead>
                <tbody className={`divide-y ${dark ? 'divide-slate-800/60' : 'divide-slate-200'}`}>
                  {users.map((u) => {
                    const isSelf = authUser?.email === u.email;
                    return (
                      <tr key={u.id} className={rowHover}>
                        <td className={`py-3 font-bold ${bodyText}`}>{u.name}</td>
                        <td className={`py-3 ${mutedText}`}>{u.email}</td>
                        <td className="py-3">
                          <span className="px-2.5 py-0.5 rounded-md bg-indigo-500/10 text-indigo-500 border border-indigo-500/20 font-bold text-[10px] capitalize">
                            {u.role}
                          </span>
                        </td>
                        <td className="py-3">
                          <span className={`px-2.5 py-0.5 rounded-md font-bold text-[10px] border ${
                            u.status === 'active'
                              ? 'bg-emerald-500/10 text-emerald-500 border-emerald-500/20'
                              : 'bg-red-500/10 text-red-500 border-red-500/20'
                          }`}>
                            {u.status}
                          </span>
                        </td>
                        <td className={`py-3 ${mutedText}`}>{u.analyses_count}</td>
                        <td className={`py-3 ${mutedText}`}>{adminDate(u.created_at)}</td>
                        <td className={`py-3 ${mutedText}`}>{adminDate(u.last_login)}</td>
                        <td className="py-3 text-right">
                          {isSelf ? (
                            <span className={`text-[10px] ${mutedText}`}>You</span>
                          ) : (
                            <button
                              disabled={statusBusy === u.id}
                              onClick={() => toggleUserStatus(u)}
                              className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-lg border font-bold text-[10px] disabled:opacity-50 transition ${
                                u.status === 'active'
                                  ? 'border-red-500/30 bg-red-500/10 text-red-500 hover:bg-red-500/20'
                                  : 'border-emerald-500/30 bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20'
                              }`}
                            >
                              <Ban className="w-3 h-3" />
                              {statusBusy === u.id ? 'Saving...' : u.status === 'active' ? 'Block' : 'Unblock'}
                            </button>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}

          <div className="flex gap-2 justify-between items-center text-xs pt-1">
            <button
              disabled={usersPage <= 1 || usersLoading}
              onClick={() => loadUsers(usersPage - 1)}
              className={`px-3 py-1.5 rounded-lg border font-semibold disabled:opacity-40 transition ${
                dark ? 'bg-slate-800 border-slate-700 text-slate-300' : 'bg-slate-100 border-slate-300 text-slate-700'
              }`}
            >
              Previous
            </button>
            <span className={`${mutedText} font-semibold`}>Page {usersPage}</span>
            <button
              disabled={users.length < ADMIN_PAGE_SIZE || usersLoading}
              onClick={() => loadUsers(usersPage + 1)}
              className={`px-3 py-1.5 rounded-lg border font-semibold disabled:opacity-40 transition ${
                dark ? 'bg-slate-800 border-slate-700 text-slate-300' : 'bg-slate-100 border-slate-300 text-slate-700'
              }`}
            >
              Next
            </button>
          </div>
        </div>
      )}

      {adminTab === 'logs' && (
        <div className={`${cardClass} space-y-4`}>
          <div className="flex items-center justify-between border-b pb-3" style={{ borderColor: dark ? 'rgba(51, 65, 85, 0.5)' : '#e2e8f0' }}>
            <div>
              <h3 className={`text-sm font-bold ${dark ? 'text-white' : 'text-slate-900'}`}>Audit Logs</h3>
              <p className={`text-[11px] ${mutedText}`}>All recorded account, analysis, and admin events.</p>
            </div>
            <button onClick={() => loadLogs(logsPage)} className={refreshBtn}>Refresh</button>
          </div>

          {logsErr && <p className="text-red-500 text-xs font-semibold">{logsErr}</p>}
          {logsLoading && <p className={`text-xs text-center py-6 ${mutedText}`}>Loading audit logs...</p>}
          {!logsLoading && logs.length === 0 && !logsErr && (
            <p className={`text-xs text-center py-6 ${mutedText}`}>No audit logs yet.</p>
          )}

          <div className="space-y-2 max-h-[520px] overflow-y-auto">
            {!logsLoading && logs.map((l) => {
              const details = Object.entries(l.activity_details || {})
                .filter(([, v]) => v != null && v !== '')
                .map(([k, v]) => `${k.replace(/_/g, ' ')}: ${v}`)
                .join(' · ');
              return (
                <div
                  key={l.id}
                  className={`p-3 rounded-xl border text-xs flex items-start justify-between gap-3 ${
                    dark ? 'bg-[#0b101e] border-slate-800' : 'bg-slate-50 border-slate-200'
                  }`}
                >
                  <div className="min-w-0">
                    <p className={`font-bold ${bodyText}`}>{activityLabel(l.action)}</p>
                    <p className={`text-[10px] ${mutedText} truncate`}>
                      {l.user_email || l.user_id}{details ? ` · ${details}` : ''}
                    </p>
                  </div>
                  <span className={`text-[10px] ${mutedText} shrink-0`}>{adminDate(l.timestamp)}</span>
                </div>
              );
            })}
          </div>

          <div className="flex gap-2 justify-between items-center text-xs pt-1">
            <button
              disabled={logsPage <= 1 || logsLoading}
              onClick={() => loadLogs(logsPage - 1)}
              className={`px-3 py-1.5 rounded-lg border font-semibold disabled:opacity-40 transition ${
                dark ? 'bg-slate-800 border-slate-700 text-slate-300' : 'bg-slate-100 border-slate-300 text-slate-700'
              }`}
            >
              Previous
            </button>
            <span className={`${mutedText} font-semibold`}>Page {logsPage}</span>
            <button
              disabled={logs.length < ADMIN_PAGE_SIZE || logsLoading}
              onClick={() => loadLogs(logsPage + 1)}
              className={`px-3 py-1.5 rounded-lg border font-semibold disabled:opacity-40 transition ${
                dark ? 'bg-slate-800 border-slate-700 text-slate-300' : 'bg-slate-100 border-slate-300 text-slate-700'
              }`}
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

/* =====================================================================
   10. PROFILE MODULE COMPONENT (WITH BORDERED TABS)
   ===================================================================== */
const ACTIVITY_LABELS = {
  register: 'Account created',
  login: 'Signed in',
  logout: 'Signed out',
  profile_updated: 'Profile updated',
  password_changed: 'Password changed',
  password_reset: 'Password reset via email',
  text_analysis: 'Text analyzed',
  code_analysis: 'Code analyzed',
  text_transformation: 'Text rewritten',
  code_transformation: 'Code transformed',
  verification_generated: 'Verification test generated',
  verification_submitted: 'Verification test submitted',
  report_viewed: 'Report viewed',
  analysis_deleted: 'Analysis deleted',
  user_status_changed: 'User status changed',
};

const activityLabel = (action) =>
  ACTIVITY_LABELS[action] ||
  String(action || '').replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());

function ProfileModule({ currentUser, setCurrentUser, updateUser }) {
  const { dark } = useTheme();
  const [profileTab, setProfileTab] = useState('personal');

  const [saving, setSaving] = useState(false);
  const [saveMsg, setSaveMsg] = useState('');
  const [saveErr, setSaveErr] = useState('');

  const [passwords, setPasswords] = useState({ current: '', next: '', confirm: '' });
  const [pwdSaving, setPwdSaving] = useState(false);
  const [pwdMsg, setPwdMsg] = useState('');
  const [pwdErr, setPwdErr] = useState('');

  const [activity, setActivity] = useState([]);
  const [activityTotal, setActivityTotal] = useState(0);
  const [activityPage, setActivityPage] = useState(1);
  const [activityLoading, setActivityLoading] = useState(false);
  const [activityErr, setActivityErr] = useState('');

  const loadActivity = async (p = 1) => {
    setActivityLoading(true);
    setActivityErr('');
    try {
      const { data } = await api.get('/api/auth/activity', {
        params: { page: p, page_size: 15 },
      });
      setActivity(data.items || []);
      setActivityTotal(data.total || 0);
      setActivityPage(data.page || p);
    } catch (e) {
      setActivityErr(errMsg(e, 'Could not load activity log'));
    } finally {
      setActivityLoading(false);
    }
  };

  useEffect(() => {
    if (profileTab === 'activity') loadActivity(1);
  }, [profileTab]);

  const handleSaveProfile = async () => {
    setSaving(true);
    setSaveMsg('');
    setSaveErr('');
    try {
      const { data } = await api.patch('/api/auth/me', {
        name: currentUser.name,
        email: currentUser.email,
      });
      if (updateUser) updateUser(data);
      setCurrentUser((prev) => ({
        ...prev,
        name: data.name,
        email: data.email,
        role: data.role === 'admin' ? 'Administrator' : 'User',
      }));
      setSaveMsg('Profile updated successfully.');
    } catch (e) {
      setSaveErr(errMsg(e, 'Could not save profile'));
    } finally {
      setSaving(false);
    }
  };

  const handleChangePassword = async (e) => {
    e.preventDefault();
    setPwdMsg('');
    setPwdErr('');
    if (passwords.next.length < 8) {
      setPwdErr('New password must be at least 8 characters.');
      return;
    }
    if (passwords.next !== passwords.confirm) {
      setPwdErr('New passwords do not match.');
      return;
    }
    setPwdSaving(true);
    try {
      const { data } = await api.post('/api/auth/change-password', {
        current_password: passwords.current,
        new_password: passwords.next,
      });
      setPwdMsg(data.message || 'Password changed successfully.');
      setPasswords({ current: '', next: '', confirm: '' });
    } catch (err) {
      setPwdErr(errMsg(err, 'Could not change password'));
    } finally {
      setPwdSaving(false);
    }
  };

  const fieldClass = `w-full px-3.5 py-2.5 rounded-xl border text-xs focus:outline-none focus:border-indigo-500 ${
    dark ? 'bg-[#0b101e] border-slate-800 text-slate-200' : 'bg-slate-50 border-slate-200 text-slate-900'
  }`;
  const labelClass = `block mb-1 font-bold ${dark ? 'text-slate-400' : 'text-slate-600'}`;
  const primaryBtnClass =
    'px-5 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-bold text-xs shadow-md shadow-indigo-600/25 border border-indigo-400/40 hover:opacity-95 disabled:opacity-50 transition';

  return (
    <div className="space-y-6">
      <div>
        <h1 className={`text-2xl font-black ${dark ? 'text-white' : 'text-slate-900'}`}>User Profile & Preferences</h1>
        <p className={`text-xs ${dark ? 'text-slate-400' : 'text-slate-600'} mt-1 font-medium`}>
          Manage your personal details, password, and account activity.
        </p>
      </div>

      {/* User Header Card */}
      <div className={`rounded-2xl border p-5 flex items-center gap-4 ${
        dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
      }`}>
        <div className="w-16 h-16 rounded-full bg-gradient-to-tr from-indigo-500 to-pink-500 flex items-center justify-center text-xl font-bold text-white shadow-lg">
          {currentUser.name.slice(0, 2).toUpperCase()}
        </div>
        <div>
          <h3 className={`text-base font-extrabold ${dark ? 'text-white' : 'text-slate-900'}`}>{currentUser.name}</h3>
          <p className={`text-xs ${dark ? 'text-slate-400' : 'text-slate-500'}`}>{currentUser.role}</p>
        </div>
      </div>

      {/* Bordered Profile Tabs */}
      <div className={`inline-flex items-center gap-1.5 p-1 rounded-xl border shadow-inner ${
        dark ? 'border-slate-800 bg-slate-950/70' : 'border-slate-200 bg-slate-100/90'
      }`}>
        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={() => setProfileTab('personal')}
          className={`px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all ${
            profileTab === 'personal'
              ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
              : dark
              ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
              : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
          }`}
        >
          <User className="w-3.5 h-3.5" />
          Personal Info
        </motion.button>
        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={() => setProfileTab('security')}
          className={`px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all ${
            profileTab === 'security'
              ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
              : dark
              ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
              : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
          }`}
        >
          <KeyRound className="w-3.5 h-3.5" />
          Security & Password
        </motion.button>
        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={() => setProfileTab('activity')}
          className={`px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all ${
            profileTab === 'activity'
              ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
              : dark
              ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
              : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
          }`}
        >
          <Activity className="w-3.5 h-3.5" />
          Activity Log
        </motion.button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Tab Content */}
        <div className={`lg:col-span-8 min-w-0 rounded-2xl border p-6 space-y-4 ${
          dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
        }`}>
          {profileTab === 'personal' && (
            <form
              onSubmit={(e) => { e.preventDefault(); handleSaveProfile(); }}
              className="space-y-4"
            >
              <div className="grid sm:grid-cols-2 gap-4 text-xs">
                <div>
                  <label className={labelClass}>Full Name</label>
                  <input
                    type="text"
                    value={currentUser.name}
                    onChange={(e) => setCurrentUser({ ...currentUser, name: e.target.value })}
                    className={fieldClass}
                  />
                </div>
                <div>
                  <label className={labelClass}>Email</label>
                  <input
                    type="email"
                    value={currentUser.email}
                    onChange={(e) => setCurrentUser({ ...currentUser, email: e.target.value })}
                    className={fieldClass}
                  />
                </div>
              </div>
              {saveErr && <p className="text-red-500 text-xs font-semibold">{saveErr}</p>}
              {saveMsg && <p className="text-emerald-500 text-xs font-semibold">{saveMsg}</p>}
              <div className="flex justify-end pt-1">
                <button type="submit" disabled={saving} className={primaryBtnClass}>
                  {saving ? 'Saving...' : 'Save Changes'}
                </button>
              </div>
            </form>
          )}

          {profileTab === 'security' && (
            <form onSubmit={handleChangePassword} className="space-y-4">
              <div>
                <h3 className={`text-sm font-bold ${dark ? 'text-white' : 'text-slate-900'}`}>Change Password</h3>
                <p className={`text-[11px] mt-0.5 ${dark ? 'text-slate-400' : 'text-slate-500'}`}>
                  Verify your current password, then choose a new one (at least 8 characters).
                </p>
              </div>
              <div className="grid sm:grid-cols-1 gap-3 text-xs max-w-md">
                <div>
                  <label className={labelClass}>Current Password</label>
                  <PasswordField
                    compact
                    autoComplete="current-password"
                    placeholder="Current password"
                    value={passwords.current}
                    onChange={(e) => setPasswords({ ...passwords, current: e.target.value })}
                  />
                </div>
                <div>
                  <label className={labelClass}>New Password</label>
                  <PasswordField
                    compact
                    placeholder="New password"
                    value={passwords.next}
                    onChange={(e) => setPasswords({ ...passwords, next: e.target.value })}
                  />
                </div>
                <div>
                  <label className={labelClass}>Confirm New Password</label>
                  <PasswordField
                    compact
                    placeholder="Confirm new password"
                    value={passwords.confirm}
                    onChange={(e) => setPasswords({ ...passwords, confirm: e.target.value })}
                  />
                </div>
              </div>
              {pwdErr && <p className="text-red-500 text-xs font-semibold">{pwdErr}</p>}
              {pwdMsg && <p className="text-emerald-500 text-xs font-semibold">{pwdMsg}</p>}
              <div className="flex justify-end pt-1">
                <button type="submit" disabled={pwdSaving} className={primaryBtnClass}>
                  {pwdSaving ? 'Updating...' : 'Update Password'}
                </button>
              </div>
            </form>
          )}

          {profileTab === 'activity' && (
            <div className="space-y-4 min-w-0">
              <div className="flex items-center justify-between gap-2 border-b pb-3" style={{ borderColor: dark ? 'rgba(51, 65, 85, 0.5)' : '#e2e8f0' }}>
                <div className="min-w-0">
                  <h3 className={`text-sm font-bold ${dark ? 'text-white' : 'text-slate-900'}`}>Your Activity</h3>
                  <p className={`text-[11px] ${dark ? 'text-slate-400' : 'text-slate-500'}`}>{activityTotal} recorded event{activityTotal === 1 ? '' : 's'}</p>
                </div>
                <button
                  onClick={() => loadActivity(activityPage)}
                  className="shrink-0 text-xs text-indigo-500 font-bold hover:underline"
                >
                  Refresh
                </button>
              </div>

              {activityErr && <p className="text-red-500 text-xs font-semibold">{activityErr}</p>}

              <div className="space-y-2 max-h-[420px] overflow-y-auto min-w-0">
                {activityLoading && (
                  <p className={`text-xs text-center py-6 ${dark ? 'text-slate-400' : 'text-slate-500'}`}>Loading activity...</p>
                )}
                {!activityLoading && activity.length === 0 && (
                  <p className={`text-xs text-center py-6 ${dark ? 'text-slate-400' : 'text-slate-500'}`}>No activity recorded yet.</p>
                )}
                {!activityLoading && activity.map((a) => {
                  const detail = Object.entries(a.details || {})
                    .filter(([, v]) => v != null && v !== '')
                    .map(([k, v]) => `${k.replace(/_/g, ' ')}: ${v}`)
                    .join(' · ');
                  return (
                    <div
                      key={a.id}
                      className={`p-3 rounded-xl border text-xs flex items-start justify-between gap-3 min-w-0 ${
                        dark ? 'bg-[#0b101e] border-slate-800' : 'bg-slate-50 border-slate-200'
                      }`}
                    >
                      <div className="min-w-0 flex-1">
                        <p className={`font-bold ${dark ? 'text-slate-200' : 'text-slate-800'}`}>{activityLabel(a.action)}</p>
                        {detail && <p className="text-[10px] text-slate-500 truncate mt-0.5">{detail}</p>}
                      </div>
                      <span className="text-[10px] text-slate-500 shrink-0 whitespace-nowrap">
                        {a.timestamp ? new Date(a.timestamp).toLocaleDateString() : ''}
                      </span>
                    </div>
                  );
                })}
              </div>

              <div className="flex gap-2 justify-between items-center text-xs pt-1">
                <button
                  disabled={activityPage <= 1 || activityLoading}
                  onClick={() => loadActivity(activityPage - 1)}
                  className={`px-3 py-1.5 rounded-lg border font-semibold disabled:opacity-40 transition ${
                    dark ? 'bg-slate-800 border-slate-700 text-slate-300' : 'bg-slate-100 border-slate-300 text-slate-700'
                  }`}
                >
                  Previous
                </button>
                <span className="text-slate-500 font-semibold">Page {activityPage}</span>
                <button
                  disabled={activity.length < 15 || activityLoading}
                  onClick={() => loadActivity(activityPage + 1)}
                  className={`px-3 py-1.5 rounded-lg border font-semibold disabled:opacity-40 transition ${
                    dark ? 'bg-slate-800 border-slate-700 text-slate-300' : 'bg-slate-100 border-slate-300 text-slate-700'
                  }`}
                >
                  Next
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Motivational Card */}
        <div className={`lg:col-span-4 rounded-2xl border p-6 flex flex-col justify-between text-center relative overflow-hidden ${
          dark
            ? 'bg-gradient-to-b from-[#1b1938] to-[#0d1222] border-indigo-500/20 text-white'
            : 'bg-gradient-to-b from-indigo-50 to-purple-50 border-indigo-200 text-slate-800 shadow-sm'
        }`}>
          <div className="space-y-4">
            <span className="w-12 h-12 rounded-full bg-indigo-500/20 flex items-center justify-center mx-auto text-indigo-500">
              <Sparkles className="w-6 h-6" />
            </span>
            <p className={`text-xs italic leading-relaxed ${dark ? 'text-slate-300' : 'text-slate-600'}`}>
              "Continuous verification and knowledge rewriting empower true understanding."
            </p>
            <p className="text-[10px] font-bold text-indigo-500 tracking-wider uppercase">— Nexus Academic Core</p>
          </div>
        </div>
      </div>
    </div>
  );
}

/* =====================================================================
   11. PDF/DOC UPLOAD & HISTORY MODULE (WITH BORDERED TABS)
   ===================================================================== */
function HistoryWithUpload({ onNavigate, setSharedAnalysis, setSharedContent } = {}) {
  const { dark } = useTheme();
  const [historyTab, setHistoryTab] = useState('records'); // 'upload' | 'records'
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [batchProgress, setBatchProgress] = useState(null);
  const [batchReport, setBatchReport] = useState(null);

  const openWithAnalysis = async (item, target) => {
    setError('');
    if (target === 'verification') {
      if (setSharedAnalysis) {
        setSharedAnalysis({ analysis_id: item.analysis_id, input_type: item.input_type });
      }
      onNavigate('verification');
      return;
    }
    try {
      const { data } = await api.get(`/api/history/${item.analysis_id}`);
      if (setSharedAnalysis) {
        setSharedAnalysis({ analysis_id: item.analysis_id, input_type: item.input_type });
      }
      if (setSharedContent) setSharedContent(data.original_content || '');
      onNavigate(target);
    } catch (e) {
      setError(errMsg ? errMsg(e, 'Could not open analysis') : 'Could not open analysis');
    }
  };

  const handleUploadFiles = async (fileList) => {
    const files = Array.from(fileList || []);
    if (!files.length) return;
    const usable = (file) => {
      const name = file?.name || '';
      if (!name || name.startsWith('.') || name.startsWith('~$')) return false;
      return TEXT_FILE_RE.test(name) || CODE_FILE_RE.test(name);
    };
    setError('');
    setBatchReport(null);
    const supported = files.filter(usable);
    const skipped = files.length - supported.length;
    if (!supported.length) {
      setError('No supported files found. Choose a PDF, DOCX, TXT, MD, or source-code file.');
      return;
    }
    const queue = supported.slice(0, 25);
    const overflow = supported.length - queue.length;
    setUploading(true);
    setBatchProgress({ total: queue.length, done: 0, current: queue[0].name });
    const succeeded = [];
    const failed = [];
    for (let i = 0; i < queue.length; i += 1) {
      const file = queue[i];
      setBatchProgress({ total: queue.length, done: i, current: file.name });
      try {
        const form = new FormData();
        form.append('file', file);
        await api.post('/api/analyze/upload', form);
        succeeded.push(file.name);
      } catch (e) {
        failed.push({ name: file.name, error: errMsg(e, 'Upload failed') });
      }
      setBatchProgress({ total: queue.length, done: i + 1, current: file.name });
    }
    setBatchReport({ total: queue.length, succeeded, failed, skipped: skipped + overflow });
    setBatchProgress(null);
    setUploading(false);
    if (succeeded.length > 0) {
      setHistoryTab('records');
      load(1);
    } else {
      setError(`${failed.length} file(s) could not be analyzed. See details above.`);
    }
  };

  const load = async (p = 1) => {
    setLoading(true);
    setError('');
    try {
      const { data } = await api.get(`/api/history?page=${p}&page_size=20`);
      setItems(data.items || []);
      setTotal(data.total || 0);
      setPage(data.page || p);
    } catch (e) {
      setError(errMsg ? errMsg(e, 'Could not load history') : 'Could not load history');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(1); }, []);

  const remove = async (id) => {
    if (!window.confirm('Delete this analysis and all related records?')) return;
    try {
      await api.delete(`/api/history/${id}`);
      load(page);
    } catch (e) {
      setError(errMsg ? errMsg(e, 'Delete failed') : 'Delete failed');
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className={`text-2xl font-black ${dark ? 'text-white' : 'text-slate-900'}`}>History & Document Vault</h1>
        <p className={`text-xs ${dark ? 'text-slate-400' : 'text-slate-600'} mt-1 font-medium`}>
          Access previously processed text/code analyses and upload new files for batch processing.
        </p>
      </div>

      {/* Bordered Tab Switcher */}
      <div className={`inline-flex flex-wrap items-center gap-1.5 p-1 rounded-xl border shadow-inner max-w-full ${
        dark ? 'border-slate-800 bg-slate-950/70' : 'border-slate-200 bg-slate-100/90'
      }`}>
        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={() => setHistoryTab('records')}
          className={`px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all ${
            historyTab === 'records'
              ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
              : dark
              ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
              : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
          }`}
        >
          <Clock className="w-3.5 h-3.5" />
          Analysis History Records ({loading && total === 0 ? '…' : total})
        </motion.button>
        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={() => setHistoryTab('upload')}
          className={`px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-2 border transition-all ${
            historyTab === 'upload'
              ? 'border-indigo-400/50 bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/25'
              : dark
              ? 'border-transparent text-slate-400 hover:text-white hover:border-slate-700'
              : 'border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300'
          }`}
        >
          <UploadCloud className="w-3.5 h-3.5" />
          Upload New Document
        </motion.button>
      </div>

      {batchReport && (
        <div className={`rounded-2xl border p-4 space-y-2 text-xs ${
          dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
        }`}>
          <div className="flex items-start justify-between gap-3">
            <div className="space-y-1">
              <p className={`font-bold ${dark ? 'text-slate-200' : 'text-slate-800'}`}>
                Batch upload complete: {batchReport.succeeded.length} of {batchReport.total} file(s) analyzed.
              </p>
              {batchReport.skipped > 0 && (
                <p className="text-amber-500 font-medium">
                  Skipped {batchReport.skipped} unsupported file(s). Supported formats: PDF, DOCX, TXT, MD, and common source-code files.
                </p>
              )}
              {batchReport.failed.length > 0 && (
                <ul className="space-y-1 text-red-500 font-medium">
                  {batchReport.failed.map((f) => (
                    <li key={f.name} className="break-words">• {f.name}: {f.error}</li>
                  ))}
                </ul>
              )}
            </div>
            <button
              type="button"
              onClick={() => setBatchReport(null)}
              className={`shrink-0 p-1 rounded-lg ${dark ? 'hover:bg-slate-800 text-slate-400' : 'hover:bg-slate-100 text-slate-500'}`}
              aria-label="Dismiss upload summary"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {historyTab === 'upload' ? (
          <div className={`lg:col-span-12 min-w-0 rounded-2xl border p-5 sm:p-8 text-center space-y-4 ${
            dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
          }`}>
            <div className={`border-2 border-dashed rounded-2xl p-6 sm:p-10 space-y-3 ${
              dark ? 'border-indigo-500/40 bg-[#0b101e]' : 'border-indigo-300 bg-indigo-50/50'
            }`}>
              <UploadCloud className="w-12 h-12 text-indigo-500 mx-auto" />
              <p className={`text-xs font-bold ${dark ? 'text-slate-200' : 'text-slate-800'}`}>
                Upload files or a folder to analyze (PDF, DOCX, TXT, MD, code)
              </p>
              <div className="flex flex-wrap items-center justify-center gap-2.5">
                <label className={`inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-bold text-xs cursor-pointer shadow-md shadow-indigo-600/30 border border-indigo-400/40 hover:opacity-95 transition ${uploading ? 'opacity-60 pointer-events-none' : ''}`}>
                  <UploadCloud className="w-4 h-4" />
                  {uploading ? 'Uploading & Analyzing...' : 'Choose File(s)'}
                  <input
                    type="file"
                    multiple
                    className="sr-only"
                    accept=".txt,.md,.pdf,.docx,.py,.java,.c,.h,.cpp,.cc,.cxx,.hpp,.js,.jsx,.ts,.tsx,.html,.htm,.css,.sql"
                    disabled={uploading}
                    onChange={(e) => {
                      handleUploadFiles(e.target.files);
                      e.target.value = '';
                    }}
                  />
                </label>
                <label className={`inline-flex items-center gap-2 px-5 py-2.5 rounded-xl border font-bold text-xs cursor-pointer transition ${
                  uploading ? 'opacity-60 pointer-events-none' : ''
                } ${
                  dark
                    ? 'bg-slate-800 border-slate-700 text-white hover:bg-slate-700'
                    : 'bg-white border-slate-300 text-slate-800 hover:bg-slate-50'
                }`}>
                  <FolderOpen className="w-4 h-4 text-indigo-500" />
                  Choose Folder
                  <input
                    type="file"
                    multiple
                    className="sr-only"
                    accept=".txt,.md,.pdf,.docx,.py,.java,.c,.h,.cpp,.cc,.cxx,.hpp,.js,.jsx,.ts,.tsx,.html,.htm,.css,.sql"
                    disabled={uploading}
                    ref={(el) => {
                      if (el) {
                        el.setAttribute('webkitdirectory', '');
                        el.setAttribute('directory', '');
                      }
                    }}
                    onChange={(e) => {
                      handleUploadFiles(e.target.files);
                      e.target.value = '';
                    }}
                  />
                </label>
              </div>
              {uploading && batchProgress && (
                <div className="space-y-1.5 max-w-md mx-auto">
                  <p className="text-[11px] font-semibold text-indigo-500">
                    Analyzing {Math.min(batchProgress.done + 1, batchProgress.total)} of {batchProgress.total}:{' '}
                    <span className={`inline-block max-w-[220px] truncate align-bottom ${dark ? 'text-slate-200' : 'text-slate-700'}`}>
                      {batchProgress.current}
                    </span>
                  </p>
                  <div className={`h-1.5 rounded-full overflow-hidden ${dark ? 'bg-slate-800' : 'bg-indigo-100'}`}>
                    <div
                      className="h-full rounded-full bg-gradient-to-r from-indigo-500 to-purple-500 transition-all"
                      style={{ width: `${Math.round((batchProgress.done / batchProgress.total) * 100) || 0}%` }}
                    />
                  </div>
                </div>
              )}
              {error && <p className="text-red-500 text-xs font-semibold">{error}</p>}
              <p className="text-[10px] text-slate-500 pt-2">
                Select up to 25 files at once · Direct extraction with PyMuPDF and python-docx · Max 5 MB per file
              </p>
              <p className="text-[10px] text-slate-500">
                On phones, use Choose File(s) to pick multiple files from a folder. On desktop, Choose Folder analyzes the whole folder.
              </p>
            </div>
            <button
              onClick={() => onNavigate('text-analysis')}
              className={`px-4 py-2 rounded-xl text-xs font-bold border transition ${
                dark ? 'bg-slate-800 border-slate-700 text-white' : 'bg-slate-100 border-slate-300 text-slate-800'
              }`}
            >
              Open in Text Analysis
            </button>
          </div>
        ) : (
          <div className={`lg:col-span-12 min-w-0 rounded-2xl border p-5 space-y-4 ${
            dark ? 'bg-slate-900/80 border-slate-800' : 'bg-white border-slate-200 shadow-sm'
          }`}>
            <div className="flex justify-between items-center gap-2 border-b pb-3" style={{ borderColor: dark ? 'rgba(51, 65, 85, 0.5)' : '#e2e8f0' }}>
              <h3 className={`text-sm font-bold truncate ${dark ? 'text-white' : 'text-slate-900'}`}>Stored Records ({loading && total === 0 ? '…' : total})</h3>
              <button onClick={() => load(page)} className="shrink-0 text-xs text-indigo-500 font-bold hover:underline">
                Refresh
              </button>
            </div>

            {error && <p className="text-red-500 text-xs font-semibold">{error}</p>}

            <div className="space-y-2.5 max-h-[500px] overflow-auto min-w-0">
              {loading && items.length === 0 && (
                <div className={`flex items-center justify-center gap-2 text-xs font-semibold py-6 ${
                  dark ? 'text-slate-400' : 'text-slate-500'
                }`}>
                  <RefreshCw className="w-3.5 h-3.5 animate-spin text-indigo-500" />
                  Loading history...
                </div>
              )}
              {items.map((a) => (
                <div key={a.analysis_id} className={`p-3.5 rounded-xl border text-xs space-y-1.5 transition min-w-0 ${
                  dark ? 'bg-[#0b101e] border-slate-800' : 'bg-slate-50 border-slate-200'
                }`}>
                  <div className="flex items-center justify-between gap-2">
                    <span className={`shrink-0 px-2 py-0.5 rounded-md font-bold uppercase text-[9px] border ${
                      dark ? 'bg-slate-800 border-slate-700 text-indigo-400' : 'bg-indigo-50 border-indigo-200 text-indigo-700'
                    }`}>
                      {a.input_type}
                    </span>
                    <span className="text-slate-400 text-[11px]">{a.created_at ? new Date(a.created_at).toLocaleDateString() : ''}</span>
                  </div>
                  <p className={`font-bold truncate min-w-0 ${dark ? 'text-slate-200' : 'text-slate-800'}`}>{a.title || a.file_name || a.analysis_id.slice(0, 8)}</p>
                  <p className="text-slate-500">Quality: <b>{a.quality_score ?? '—'}</b> · AI Likelihood: <b>{a.ai_likelihood ?? '—'}%</b></p>
                  <div className="flex gap-3 flex-wrap pt-1 font-semibold">
                    <button onClick={() => window.location.href = `/report/${a.analysis_id}`} className="text-indigo-500 hover:underline">Full Report</button>
                    <button onClick={() => openWithAnalysis(a, 'verification')} className="text-emerald-500 hover:underline">Verify</button>
                    <button onClick={() => openWithAnalysis(a, 'rewriter')} className="text-purple-500 hover:underline">Rewrite</button>
                    <button onClick={() => remove(a.analysis_id)} className="text-red-500 hover:underline">Delete</button>
                  </div>
                </div>
              ))}
              {items.length === 0 && !loading && (
                <p className="text-xs text-slate-400 text-center py-6">No previous analyses recorded yet.</p>
              )}
            </div>

            <div className="flex gap-2 justify-between items-center text-xs pt-2">
              <button
                disabled={page <= 1}
                onClick={() => load(page - 1)}
                className={`px-3 py-1.5 rounded-lg border font-semibold disabled:opacity-40 transition ${
                  dark ? 'bg-slate-800 border-slate-700 text-slate-300' : 'bg-slate-100 border-slate-300 text-slate-700'
                }`}
              >
                Previous
              </button>
              <span className="text-slate-500 font-semibold">Page {page}</span>
              <button
                disabled={items.length < 20}
                onClick={() => load(page + 1)}
                className={`px-3 py-1.5 rounded-lg border font-semibold disabled:opacity-40 transition ${
                  dark ? 'bg-slate-800 border-slate-700 text-slate-300' : 'bg-slate-100 border-slate-300 text-slate-700'
                }`}
              >
                Next
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
