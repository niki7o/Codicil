import { safe } from '../safe.js'
import { Link } from '../router.jsx'
import { B, Icon, StatusChip, TypeChip, billPath, obj } from '../ui.jsx'
import { Unit102 } from './Bill.jsx'

export default function Signal() {
  return (
    <div className="wrap"><div className="read">
      <p className="small no-print"><Link to={`${billPath(B.sign)}#u102`}><Icon name="back" /> {B.title}, {B.sign}</Link></p>
      <div className="page-head">
        <h1 id="h-page" tabIndex={-1}>§ 102 (нов): изменение на {obj(B.s102.law)}</h1>
        <div className="chips"><TypeChip type="law" /><StatusChip status="adopted_plenary" /></div>
      </div>
      <Unit102 single />
      <p className="small no-print"><a href={safe(B.report.url)}><Icon name="ext" /> Оригиналът: доклад № {B.report.stan} в parliament.bg</a></p>
    </div></div>
  )
}
