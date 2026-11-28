import { useId, useState } from 'react'

// Long paragraphs are shortened on screen; the whole excerpt is one button away.
export default function Excerpt({ record }) {
  const [open, setOpen] = useState(false)
  const id = useId()
  const long = record.quote.split('\n').length > 6 || record.quote.length > 520
  const label = record.kind === 'added' ? 'Откъс от стенограмата на гласуването' : 'Текстът на параграфа'
  return (
    <div className="excerpt-wrap">
      <p className="excerpt-label">{label}:</p>
      <blockquote id={id} className={long && !open ? 'excerpt clamped' : 'excerpt'}>{record.quote}</blockquote>
      {long && (
        <button type="button" className="text-btn" aria-expanded={open} aria-controls={id} onClick={() => setOpen(!open)}>
          {open ? 'Покажи по-малко' : 'Покажи целия откъс'}
        </button>
      )}
      {record.truncated && <p className="meta">Откъсът свършва преди края на параграфа. Целият текст е в оригинала.</p>}
      {record.file?.endsWith('.rtf') && <p className="meta">При този файл номерата на точките може да липсват. Сравни с оригинала.</p>}
      {record.partial && <p className="meta">Самата промяна не е в откъса. Прочети я в оригинала.</p>}
    </div>
  )
}
