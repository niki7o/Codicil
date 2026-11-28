import KnownGap from '../components/KnownGap.jsx'
import Limits from '../components/Limits.jsx'

export default function LimitsPage() {
  return (
    <section className="wrap">
      <h1 className="page-title">Какво знаем и какво не</h1>
      <Limits />
      <KnownGap />
    </section>
  )
}
