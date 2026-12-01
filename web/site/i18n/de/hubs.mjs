/** Download, Pricing and About pages (German). Same facts as the French pages (web/site/hubs.mjs). */
export const HUBS = [
  { key: 'download', slug: 'download', name: 'HOMI herunterladen', title: 'HOMI im App Store herunterladen (iPhone) | HOMI',
    desc: 'HOMI ist im App Store für iPhone erhältlich: kostenloser Download, Premium-Abo mit 3 Tagen Testphase je nach Berechtigung. Auch im Browser nutzbar.',
    eyebrow: 'Download', h1: ['HOMI herunterladen.', 'Im App Store erhältlich.'], shot: 'accueil',
    lead: 'HOMI ist seit dem 28. November 2026 auf dem iPhone erhältlich. Der Download ist kostenlos; dein Konto und deine Daten sind auf dem iPhone und im Browser dieselben.',
    cta: [['Im App Store laden', '{{APPSTORE}}'], ['HOMI im Browser öffnen', '/app']],
    sections: [
      ['Auf dem iPhone', ['Tippe auf „Im App Store laden“ und dann auf „Laden“.', 'Melde dich mit deinem HOMI-Konto an oder erstelle eines.', 'Lade den anderen Elternteil in der App ein: Er oder sie tritt dem Haushalt mit einem Code bei.']],
      ['Auf Android und am Computer', ['HOMI funktioniert in aktuellen Versionen von Chrome, Edge, Firefox und Safari.', 'Auf Android bietet das Browsermenü „Zum Startbildschirm hinzufügen“ an.']],
      ['Abo', ['Der Download ist kostenlos; HOMI Premium schaltet alle Tools frei.', 'Preise und kostenlose Testphase: siehe Seite Preise; berechnet wird der Preis, den der App Store anzeigt.']],
    ],
    faq: [
      ['Ist HOMI im App Store erhältlich?', 'Ja, HOMI ist seit dem 28. November 2026 im App Store für iPhone als kostenloser Download erhältlich.'],
      ['Brauche ich ein Konto, um HOMI zu nutzen?', 'Ja, mit einem Konto findest du deine Daten auf all deinen Geräten wieder und kannst sie mit den Mitgliedern deines Haushalts teilen, die du einlädst.'],
    ] },
  { key: 'pricing', slug: 'pricing', name: 'Preise', title: 'Preise für HOMI Premium — monatlich, 6 Monate oder jährlich, 3 Tage kostenlos testen',
    desc: 'HOMI-Premium-Abos: 14,99 € pro Monat, 69,99 € für 6 Monate oder 119,99 € pro Jahr, mit 3 Tagen kostenloser Testphase je nach Berechtigung. Ein Abo gilt für den ganzen Haushalt.',
    eyebrow: 'Preise', h1: ['Ein Abo.', 'Die ganze Familie.'], shot: 'outils',
    lead: 'HOMI Premium schaltet alle Tools frei, für dich und den anderen Elternteil. Das Abo wird über den App Store verwaltet und ist jederzeit kündbar.',
    cta: [['Im App Store laden', '{{APPSTORE}}'], ['Funktionen ansehen', '{{P}}/features']],
    extra: `<section class="chapter tight" aria-labelledby="t-plans"><div class="wrap"><h2 id="t-plans" class="h2">Die Abos</h2><ul class="plans">
<li class="card plan plan-best"><p class="plan-badge">Bester Preis</p><h3>Jährlich</h3><p class="plan-price">119,99 €<span> / Jahr</span></p><p class="plan-eq">etwa 10 € pro Monat, −33 % gegenüber monatlich</p></li>
<li class="card plan"><h3>6 Monate</h3><p class="plan-price">69,99 €<span> / 6 Monate</span></p><p class="plan-eq">etwa 11,67 € pro Monat, −22 %</p></li>
<li class="card plan"><h3>Monatlich</h3><p class="plan-price">14,99 €<span> / Monat</span></p><p class="plan-eq">keine Mindestlaufzeit</p></li>
</ul><p class="fine">3 Tage kostenlos testen bei jedem Abo, gemäß den Berechtigungsbedingungen des App Store. Preise in Euro inklusive MwSt.; außerhalb des Euroraums, und in jedem Fall, gilt der Preis, den der App Store beim Kauf anzeigt.</p></div></section>`,
    sections: [
      ['In Premium enthalten', ['Alle HOMI-Tools: Schwangerschaft, Baby, Kind, Familienorganisation, Paar, Community.', 'Geteilt mit dem anderen Elternteil im Haushalt.', 'Aura online mit aktivem Abo, im Rahmen des Nutzungslimits des Abos (während der Testphase nicht enthalten).']],
      ['Immer kostenlos', ['Notrufnummern und Notfallseiten.', 'Offizielle Produktrückrufe.', 'Export und Löschung deiner Daten.']],
      ['Verlängerung', ['Das Abo verlängert sich am Ende jedes Zeitraums automatisch.', 'Kündige jederzeit in den Einstellungen deiner Apple-ID, spätestens 24 Stunden vor der Verlängerung.', 'Wenn du nicht vor Ende der Testphase kündigst, wird das gewählte Abo berechnet.']],
    ],
    faq: [
      ['Was kostet HOMI?', 'HOMI Premium kostet 14,99 € pro Monat, 69,99 € für 6 Monate oder 119,99 € pro Jahr, mit 3 Tagen kostenloser Testphase je nach Berechtigung.'],
      ['Gilt das Abo für beide Eltern?', 'Ja, ein Abo wird mit dem anderen Elternteil im Haushalt geteilt.'],
      ['Wie kündige ich?', 'In den Einstellungen deiner Apple-ID unter Abonnements, spätestens 24 Stunden vor dem Verlängerungsdatum.'],
      ['Ist Aura in der Testphase enthalten?', 'Nein: Die Testphase gibt Zugang zu den Tools; Aura online erfordert ein aktives Abo.'],
    ] },
  { key: 'about', slug: 'about', name: 'Über HOMI', title: 'Über HOMI — die App für das ganze Familienleben',
    desc: 'HOMI ist eine französische Familien-App, die Schwangerschaft, Baby- und Kinderbegleitung, Haushaltsorganisation und Aura vereint, eine Assistentin, die keine medizinische Fachkraft ist.',
    eyebrow: 'Über uns', h1: ['HOMI in Kürze.', 'Was es ist, wer es herausgibt.'], shot: 'accueil',
    lead: 'HOMI ist eine App, die die Tools des Familienlebens in einem einzigen, vom Haushalt geteilten Bereich vereint: von der Verhütung und dem Kinderwunsch bis zum 10. Geburtstag deines Kindes.',
    cta: [['Funktionen ansehen', '{{P}}/features'], ['Kontakt aufnehmen', '{{P}}/contact']],
    sections: [
      ['Was HOMI ist', ['Eine Familien-App: Schwangerschaft, Baby, Kind, Haushaltsorganisation, Paar und Community.', '{{TOOL_COUNT}} echte Tools, auf dem iPhone (App Store) und im Browser.', 'Verfügbar auf Französisch, Englisch, Spanisch, Deutsch und Italienisch.']],
      ['So erreichst du uns', ['Kontakt: homixyz@gmail.com · Instagram: @homi_famille.', 'Angaben zum Herausgeber: Seite Impressum.']],
      ['Unsere Grundsätze', ['HOMI ist kein Medizinprodukt und ersetzt keine medizinische Fachkraft.', 'Aura, die Assistentin, stellt keine Diagnose und berechnet nie die Dosis eines Medikaments.', 'Die Daten einer Familie werden nur mit den Haushaltsmitgliedern geteilt, die sie einlädt.']],
    ],
    faq: [
      ['Was ist HOMI?', 'HOMI ist eine Familien-App, die Schwangerschaft, Baby- und Kinderbegleitung, Haushaltsorganisation (Aufgaben, Kalender, Übergabe zwischen den Eltern) und eine Assistentin, Aura, in einem von der Familie geteilten Bereich vereint.'],
      ['Wie kontaktiere ich HOMI?', 'Per E-Mail an homixyz@gmail.com oder über die Kontaktseite der Website. Rechtliche Angaben zum Herausgeber stehen im Impressum.'],
      ['Ist HOMI ein medizinisches Tool?', 'Nein. HOMI hilft dir, Dinge einzutragen und dich zu organisieren; es stellt keine Diagnosen und ersetzt keine medizinische Fachkraft.'],
      ['Auf welchen Geräten kann ich HOMI nutzen?', 'Auf dem iPhone mit der App aus dem App Store und in jedem aktuellen Browser auf Telefon oder Computer.'],
    ] },
];
