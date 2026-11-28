import { useSnapshotMode } from '../api.js'
import { SNAPSHOT_DATE } from '../format.js'

export default function Footer() {
  const saved = useSnapshotMode()
  return (
    <footer className="wrap">
      <p>Codicil показва публични документи на Народното събрание и „Държавен вестник“. Данни към {SNAPSHOT_DATE}</p>
      <p>Без профили, без бисквитки и без външни скриптове.</p>
      {!saved && <p><a href="/api/export.csv" download>Изтегли всички записи като таблица (CSV)</a></p>}
    </footer>
  )
}
