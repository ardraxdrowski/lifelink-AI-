const BADGE_META = {
    first_drop:     { emoji: '💧', label: 'First Drop',     desc: 'First donation' },
    third_time:     { emoji: '🩸', label: 'Thrice Hero',    desc: '3 donations' },
    '10x_donor':    { emoji: '⭐', label: '10x Donor',      desc: '10 donations' },
    '25x_legend':   { emoji: '🏆', label: 'Legend',         desc: '25 donations' },
    streak_3:       { emoji: '🔥', label: 'On a Roll',      desc: '3-donation streak' },
    verified:       { emoji: '✅', label: 'Verified Hero',  desc: 'Profile verified' },
    rapid_response: { emoji: '⚡', label: 'Quick Responder','desc': '90%+ response rate' },
  }
  
  export default function BadgeDisplay({ badges = [], showLocked = false }) {
    const earned = badges.map(b => ({ ...BADGE_META[b.id] || { emoji: '🎖️', label: b.label, desc: '' }, ...b }))
    const locked = showLocked
      ? Object.entries(BADGE_META).filter(([id]) => !badges.find(b => b.id === id)).map(([id, meta]) => ({ id, ...meta, locked: true }))
      : []
  
    return (
      <div className="flex flex-wrap gap-2">
        {earned.map(badge => (
          <div key={badge.id}
            className="flex items-center gap-2 px-3 py-1.5 bg-gold-light border border-yellow-200 rounded-full cursor-pointer hover:shadow-card transition-all"
            title={badge.desc}>
            <span className="text-base">{badge.emoji}</span>
            <span className="text-xs font-semibold text-yellow-800">{badge.label}</span>
          </div>
        ))}
        {locked.map(badge => (
          <div key={badge.id}
            className="flex items-center gap-2 px-3 py-1.5 bg-gray-50 border border-gray-200 rounded-full opacity-50"
            title={`Locked: ${badge.desc}`}>
            <span className="text-base grayscale">{badge.emoji}</span>
            <span className="text-xs font-medium text-gray-400">{badge.label}</span>
          </div>
        ))}
      </div>
    )
  }