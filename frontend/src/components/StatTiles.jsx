const TILES = [
  ['billsWithText', 'Законопроекти с прочетен текст', 'само с номер 52-602; не са всички внесени в 52-рото НС'],
  ['records', 'Записи за търсене', 'автоматично извлечени, непроверени един по един'],
  ['lawNames', 'Имена на изменяни закони', 'както са изписани в записите; може да има варианти'],
  ['addedWithVote', 'Добавки с намерен ред от гласуване', 'приети в пленарна зала; не значи, че са в сила'],
]

export default function StatTiles({ stats }) {
  return (
    <dl className="tiles">
      {TILES.map(([key, label, note]) => (
        <div className="tile" key={key}>
          <dt>{label}</dt>
          <dd>{stats?.[key] ?? '–'}</dd>
          <small>{note}</small>
        </div>
      ))}
    </dl>
  )
}
