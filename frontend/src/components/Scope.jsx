import { SNAPSHOT_DATE } from '../format.js'

// What the search covers, stated once and in the same words everywhere.
export default function Scope({ stats }) {
  const added = stats ? stats.records - stats.billTextRecords : '…'
  return (
    <p className="scope">
      Търсим в {stats?.billsWithText ?? '…'} законопроекта на Министерския съвет, чийто текст успяхме да прочетем,
      и в {added} промени, добавени между двете гласувания. Това не са всички законопроекти. Ако нищо не излезе,
      това не означава, че законът не се променя. Данните са към {SNAPSHOT_DATE}
    </p>
  )
}
