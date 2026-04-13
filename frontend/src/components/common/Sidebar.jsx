import { NavLink } from 'react-router-dom'

const navItems = [
  { to: '/',          label: '대시보드',    icon: '📊' },
  { to: '/upload',    label: '영수증 업로드', icon: '📤' },
  { to: '/receipts',  label: '지출 내역',   icon: '🧾' },
  { to: '/stats',     label: '통계 분석',   icon: '📈' },
]

export default function Sidebar() {
  return (
    <aside className="w-60 min-h-screen bg-white border-r border-slate-200 flex flex-col fixed left-0 top-0">
      {/* 로고 */}
      <div className="px-6 py-5 border-b border-slate-200">
        <h1 className="text-base font-bold text-slate-900">AI 영수증 관리</h1>
        <p className="text-xs text-slate-400 mt-0.5">Receipt Intelligence</p>
      </div>

      {/* 네비게이션 */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map(({ to, label, icon }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-indigo-50 text-indigo-600'
                  : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
              }`
            }
          >
            <span>{icon}</span>
            {label}
          </NavLink>
        ))}
      </nav>
    </aside>
  )
}
