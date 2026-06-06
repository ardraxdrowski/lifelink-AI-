import { Droplets } from 'lucide-react'
import { Link } from 'react-router-dom'

export default function Navbar() {
  return (
    <nav className="fixed top-0 left-0 right-0 z-50 bg-navy/90 backdrop-blur border-b border-white/10 px-6 py-3">
      <div className="flex items-center gap-2">
        <div className="w-7 h-7 bg-blood rounded-lg flex items-center justify-center">
          <Droplets size={14} className="text-white" />
        </div>
        <span className="font-display text-white">LifeLink AI</span>
      </div>
    </nav>
  )
}