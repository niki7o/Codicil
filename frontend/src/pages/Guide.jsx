import { useEffect } from 'react'
import ExternalLink from '../components/ExternalLink.jsx'
import HowToUse from '../components/HowToUse.jsx'
import KnownGap from '../components/KnownGap.jsx'
import { RULES_URL } from '../copy.js'
import { GLOSSARY } from '../glossary.js'

const SECTIONS = [
  ['what', 'Как се използва'],
  ['check', 'Как да провериш резултат'],
  ['words', 'Какво означават думите'],
  ['limits', 'Какво знаем и какво не'],
  ['action', 'Какво можеш да направиш'],
]

export default function Guide({ hash }) {
  useEffect(() => {
    if (!hash) return
    const heading = document.getElementById(hash === '#what' ? 'howto-title' : `${hash.slice(1)}-title`)
    heading?.scrollIntoView()
    heading?.focus({ preventScroll: true })
  }, [hash])

  return (
    <div className="wrap guide">
      <h1 className="page-title" tabIndex={-1}>Как да четем резултата</h1>
      <nav aria-label="На тази страница" className="toc">
        <ul>{SECTIONS.map(([id, label]) => <li key={id}><a href={`#${id}`}>{label}</a></li>)}</ul>
      </nav>

      <div id="what">
        <HowToUse withTry={false} />
        <h2 className="sub-title">Откъде идват данните</h2>
        <p>Codicil взема публичните текстове на законопроектите, докладите на комисиите и стенограмите от сайта на Народното събрание. Търси параграфи, които започват с „В Закона за …“ и променят друг закон. Човек проверява само примерите, отбелязани като проверени.</p>
      </div>

      <section id="check" aria-labelledby="check-title">
        <h2 id="check-title" tabIndex={-1}>Как да провериш резултат</h2>
        <ol className="plain-steps">
          <li>Отвори връзката „Провери в оригинала“ и намери посочения параграф.</li>
          <li>Сравни цитата и името на закона с оригинала.</li>
          <li>Ако е промяна, добавена между двете гласувания, отвори стенограмата и виж какво точно е гласувано. При блоково гласуване резултатът е за няколко текста заедно.</li>
          <li>За окончателния текст провери „Държавен вестник“.</li>
        </ol>
      </section>

      <section id="words" aria-labelledby="words-title">
        <h2 id="words-title" tabIndex={-1}>Какво означават думите</h2>
        <dl className="glossary">
          {GLOSSARY.map(([id, term, meaning]) => (
            <div key={id} id={id}><dt>{term}</dt><dd>{meaning}</dd></div>
          ))}
        </dl>
      </section>

      <section id="limits" aria-labelledby="limits-title">
        <h2 id="limits-title" tabIndex={-1}>Какво знаем и какво не</h2>
        <div className="two">
          <div>
            <h3>Какво сме проверили</h3>
            <ul>
              <li>Проверихме на случаен принцип 30 от намерените параграфи. И 30-те наистина променят друг закон.</li>
              <li>Тези 30 са само от законопроекти на Министерския съвет (номер 52-602): 99 от всички 288 законопроекта към 28.11.2026 г. Търсенето също обхваща само тях.</li>
              <li>Провери ги един проверяващ, AI асистентът Claude, а не двама независими души. 14 от 30-те са от един и същ законопроект.</li>
              <li>Проверката не показва колко промени сме пропуснали. Не твърдим 100% точност.</li>
            </ul>
          </div>
          <div>
            <h3>Какво не твърдим</h3>
            <ul>
              <li>Не казваме дали една промяна е законосъобразна, важна или вредна.</li>
              <li>Много от промените са обичайни, например смяна на препратка към друг закон.</li>
              <li>Не откриваме промени, при които другият закон не е назован изрично.</li>
              <li>Предложението не е приет текст. Приемането в пленарна зала не означава, че текстът вече се прилага.</li>
            </ul>
          </div>
        </div>
        <KnownGap />
      </section>

      <section id="action" aria-labelledby="action-title">
        <h2 id="action-title" tabIndex={-1}>Какво можеш да направиш</h2>
        <ul className="plain-steps">
          <li>Прочети оригинала, преди да споделиш резултат.</li>
          <li>Ако представляваш гражданска, синдикална, съсловна или браншова организация, можеш да изпратиш писмено становище до комисията по теми от дейността на организацията (чл. 31, ал. 2 от Правилника на Народното събрание).</li>
          <li>Граждани и фирми могат да изпращат писмени становища по законопроекти (чл. 73, ал. 8). Този член е в частта за първото гласуване. Дали важи и преди второто, не сме проверили.</li>
          <li>Заседанията на постоянните комисии са открити и се излъчват на живо в интернет (чл. 30, ал. 1).</li>
          <li>В Правилника не намерихме срок за становища преди второто гласуване.</li>
          <li>В примерите бутонът „Копирай фактите и източниците“ ти дава готов текст с връзките, към който да добавиш своята позиция.</li>
        </ul>
        <p><ExternalLink href={RULES_URL}>Правилник за организацията и дейността на Народното събрание</ExternalLink></p>
      </section>
    </div>
  )
}
