import ExternalLink from './ExternalLink.jsx'

// A case found by hand that the search does not cover. Read at the linked sources on 28 Nov 2026;
// the signers come from the parliament API record of the proposal.
export default function KnownGap() {
  return (
    <div className="gap">
      <h3>Пример, който търсенето пропуска</h3>
      <p>Законопроект № 52-653-09-11 за Закона за оръжията, боеприпасите, взривните вещества и пиротехническите изделия не е в данните за търсене. С предложение № 52-654-04-143 от 09.09.2026 г., подписано от Александър Иванов, Христо Гаджев и Стефан Мирев, в него се добавят промени на Закона за устройство на територията (§ 33) и на Закона за подземните богатства (§ 34). И двете са за подземни складове за взривни вещества, тоест са свързани с темата на законопроекта.</p>
      <blockquote>„(2) С наредбата по ал. 1 се определят минималните изисквания за съхранение на взривни вещества в подземни складове, които технологично обслужват процеса на добив на подземни богатства.“</blockquote>
      <p>Комисията подкрепя предложението. На 15.10.2026 г. промените са приети в пленарна зала с блоково гласуване, което обхваща и § 32 и заглавието на раздела: 167 гласували, 156 за, 6 против, 5 въздържали се. Обнародвани са в „Държавен вестник“, брой 99 от 30.10.2026 г.</p>
      <div className="sources">
        <p className="sources-label">Провери в оригинала:</p>
        <ul>
          <li><ExternalLink href="https://www.parliament.bg/bills/52/52-654-04-143.pdf">Предложението (сканиран PDF)</ExternalLink></li>
          <li><ExternalLink href="https://www.parliament.bg/api/v1/com-stan/bg/23980">Доклад на комисията</ExternalLink></li>
          <li><ExternalLink href="https://www.parliament.bg/api/v1/pl-sten/11188">Стенограма от 15.10.2026 г.</ExternalLink></li>
          <li><ExternalLink href="https://dv.parliament.bg/DVWeb/showMaterialDV.jsp?idMat=246672">„Държавен вестник“, брой 99</ExternalLink></li>
        </ul>
      </div>
      <p className="standing">Сигнал за проверка, намерен при ръчен преглед на екипа, а не от приложението. Не е оценка на законосъобразността.</p>
    </div>
  )
}
