import { useEffect, useState } from 'react'
import { Activity, AlertTriangle, Boxes, ClipboardList, Mic, Package, RefreshCw, ShoppingBasket, Wifi, WifiOff } from 'lucide-react'

type Product = {
  id: number; name: string; aliases: string; unit: string;
  current_stock: string; minimum_stock: string; purchase_cost: string | null; active: boolean
}
type Dashboard = { product_count: number; low_stock_count: number; low_stock_products: {id:number;name:string;current_stock:number;minimum_stock:number;unit:string}[]; message:string }

export default function App() {
  const [products, setProducts] = useState<Product[]>([])
  const [dashboard, setDashboard] = useState<Dashboard | null>(null)
  const [apiStatus, setApiStatus] = useState<'loading'|'online'|'offline'>('loading')
  const [activeTab, setActiveTab] = useState('Overview')

  async function loadData() {
    try {
      const [healthRes, productRes, dashboardRes] = await Promise.all([
        fetch('/api/v1/health'), fetch('/api/v1/products'), fetch('/api/v1/dashboard')
      ])
      if (!healthRes.ok || !productRes.ok || !dashboardRes.ok) throw new Error('API unavailable')
      setProducts(await productRes.json())
      setDashboard(await dashboardRes.json())
      setApiStatus('online')
    } catch {
      setApiStatus('offline')
    }
  }

  useEffect(() => { loadData() }, [])

  const nav = [
    { label: 'Overview', icon: Activity },
    { label: 'Stock', icon: Boxes },
    { label: 'Customer Demand', icon: ShoppingBasket },
    { label: 'Restock & Reports', icon: ClipboardList },
  ]

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><div className="brand-mark">K</div><div><strong>Kuber</strong><small>SMART STOCK ASSISTANT</small></div></div>
        <div className="shop-switch"><span className="shop-avatar">KS</span><div><b>Demo Kirana Store</b><small>Owner workspace</small></div></div>
        <nav>{nav.map(item => { const Icon = item.icon; return <button key={item.label} className={activeTab===item.label?'nav-item active':'nav-item'} onClick={()=>setActiveTab(item.label)}><Icon size={18}/>{item.label}</button> })}</nav>
        <div className="sidebar-bottom"><span className={`status-dot ${apiStatus}`}></span><span>{apiStatus==='online'?'Connected to Kuber':'Checking connection'}</span></div>
      </aside>

      <main className="main">
        <header className="topbar"><div><span className="eyebrow">KIRANA INVENTORY INTELLIGENCE</span><h1>{activeTab}</h1><p>Manage stock, understand demand, and plan smarter purchases.</p></div><div className="top-actions"><span className={`connection ${apiStatus}`} >{apiStatus==='online'?<Wifi size={15}/>:<WifiOff size={15}/>} {apiStatus==='online'?'System online':apiStatus==='offline'?'API unavailable':'Connecting'}</span><button className="icon-button" onClick={loadData} title="Refresh"><RefreshCw size={17}/></button></div></header>

        {activeTab==='Overview' && <>
          <section className="hero"><div><span className="hero-tag">VOICE-FIRST INVENTORY</span><h2>Your shop. Your stock.<br/><em>Just speak.</em></h2><p>Kuber helps you capture stock movements and customer demand through natural Hinglish conversations.</p><button className="voice-button" onClick={()=>alert('Voice capture module is the next implementation step. For now, use the API-backed stock dashboard.')}><Mic size={19}/> Start voice capture</button></div><div className="hero-orb"><Mic size={58}/><span>VOICE</span></div></section>
          <section className="stats-grid"><div className="stat-card"><span>Total products</span><strong>{dashboard?.product_count ?? '—'}</strong><Package/></div><div className="stat-card warning"><span>Low stock alerts</span><strong>{dashboard?.low_stock_count ?? '—'}</strong><AlertTriangle/></div><div className="stat-card"><span>API status</span><strong>{apiStatus==='online'?'Live':'—'}</strong><Activity/></div></section>
          <section className="content-grid"><div className="panel"><div className="panel-heading"><div><h3>Stock overview</h3><p>Demo inventory from PostgreSQL</p></div><button className="text-button" onClick={()=>setActiveTab('Stock')}>View all</button></div><ProductTable products={products.slice(0,5)}/></div><div className="panel"><div className="panel-heading"><div><h3>Needs attention</h3><p>Products at or below minimum level</p></div></div>{dashboard?.low_stock_products.length ? dashboard.low_stock_products.map(p=><div className="alert-row" key={p.id}><span className="alert-icon"><AlertTriangle size={16}/></span><div><b>{p.name}</b><small>{p.current_stock} {p.unit} left · Minimum {p.minimum_stock}</small></div></div>):<div className="empty">{apiStatus==='online'?'No low-stock items.':'Waiting for backend connection.'}</div>}</div></section>
        </>}

        {activeTab==='Stock' && <section className="panel"><div className="panel-heading"><div><h3>Product inventory</h3><p>Current quantities and minimum stock thresholds</p></div><span className="pill">{products.length} products</span></div><ProductTable products={products}/></section>}
        {activeTab==='Customer Demand' && <section className="panel placeholder"><ShoppingBasket size={34}/><h3>Customer demand tracking</h3><p>Next module: record unavailable-product requests without changing stock.</p></section>}
        {activeTab==='Restock & Reports' && <section className="panel placeholder"><ClipboardList size={34}/><h3>Restocking intelligence</h3><p>Next module: recommendations based on minimum stock and repeated unmet demand.</p></section>}
        <footer> Kuber Round 2 · Prototype foundation · No external AI keys required </footer>
      </main>
    </div>
  )
}

function ProductTable({products}:{products:Product[]}) {
  if (!products.length) return <div className="empty">No products loaded yet.</div>
  return <div className="table-wrap"><table><thead><tr><th>Product</th><th>Available stock</th><th>Minimum</th><th>Status</th></tr></thead><tbody>{products.map(p=>{const low=Number(p.current_stock)<=Number(p.minimum_stock);return <tr key={p.id}><td><b>{p.name}</b><small>{p.aliases}</small></td><td>{p.current_stock} {p.unit}</td><td>{p.minimum_stock} {p.unit}</td><td><span className={low?'pill danger':'pill good'}>{low?'Low stock':'Healthy'}</span></td></tr>})}</tbody></table></div>
}
