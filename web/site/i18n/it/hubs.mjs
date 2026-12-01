/** Pagine Scarica, Prezzi e Chi siamo (italiano). Stessi fatti delle pagine francesi (web/site/hubs.mjs). */
export const HUBS = [
  { key: 'download', slug: 'download', name: 'Scarica HOMI', title: 'Scarica HOMI dall’App Store (iPhone) | HOMI',
    desc: 'HOMI è disponibile sull’App Store per iPhone: download gratuito, abbonamento Premium con prova di 3 giorni secondo idoneità. Utilizzabile anche nel browser.',
    eyebrow: 'Download', h1: ['Scarica HOMI.', 'Disponibile sull’App Store.'], shot: 'accueil',
    lead: 'HOMI è disponibile su iPhone dal 28 novembre 2026. Il download è gratuito; il tuo account e i tuoi dati sono gli stessi su iPhone e nel browser.',
    cta: [['Scarica dall’App Store', '{{APPSTORE}}'], ['Apri HOMI nel browser', '/app']],
    sections: [
      ['Su iPhone', ['Tocca “Scarica dall’App Store”, poi “Ottieni”.', 'Accedi con il tuo account HOMI o creane uno.', 'Invita l’altro genitore dall’app: entra in famiglia con un codice.']],
      ['Su Android e computer', ['HOMI funziona nelle versioni recenti di Chrome, Edge, Firefox e Safari.', 'Su Android, il menu del browser propone “Aggiungi a schermata Home”.']],
      ['Abbonamento', ['Il download è gratuito; HOMI Premium sblocca tutti gli strumenti.', 'Prezzi e prova gratuita: vedi la pagina Prezzi; il prezzo addebitato è quello indicato dall’App Store.']],
    ],
    faq: [
      ['HOMI è disponibile sull’App Store?', 'Sì, HOMI è disponibile sull’App Store per iPhone dal 28 novembre 2026, con download gratuito.'],
      ['Serve un account per usare HOMI?', 'Sì, un account ti permette di ritrovare i tuoi dati su tutti i tuoi dispositivi e di condividerli con i membri della tua famiglia che inviti.'],
    ] },
  { key: 'pricing', slug: 'pricing', name: 'Prezzi', title: 'Prezzi di HOMI Premium — mensile, 6 mesi o annuale, prova gratuita di 3 giorni',
    desc: 'Piani HOMI Premium: 14,99 € al mese, 69,99 € per 6 mesi o 119,99 € all’anno, con prova gratuita di 3 giorni secondo idoneità. Un solo abbonamento copre tutta la famiglia.',
    eyebrow: 'Prezzi', h1: ['Un solo abbonamento.', 'Tutta la famiglia.'], shot: 'outils',
    lead: 'HOMI Premium sblocca tutti gli strumenti, per te e per l’altro genitore. L’abbonamento è gestito dall’App Store e si può annullare in qualsiasi momento.',
    cta: [['Scarica dall’App Store', '{{APPSTORE}}'], ['Vedi le funzionalità', '{{P}}/features']],
    extra: `<section class="chapter tight" aria-labelledby="t-plans"><div class="wrap"><h2 id="t-plans" class="h2">I piani</h2><ul class="plans">
<li class="card plan plan-best"><p class="plan-badge">Più conveniente</p><h3>Annuale</h3><p class="plan-price">119,99 €<span> / anno</span></p><p class="plan-eq">circa 10 € al mese, −33% rispetto al mensile</p></li>
<li class="card plan"><h3>6 mesi</h3><p class="plan-price">69,99 €<span> / 6 mesi</span></p><p class="plan-eq">circa 11,67 € al mese, −22%</p></li>
<li class="card plan"><h3>Mensile</h3><p class="plan-price">14,99 €<span> / mese</span></p><p class="plan-eq">nessuna durata minima</p></li>
</ul><p class="fine">Prova gratuita di 3 giorni su ogni piano, secondo le condizioni di idoneità dell’App Store. Prezzi in euro IVA inclusa; fuori dall’area euro, e in ogni caso, il prezzo addebitato è quello indicato dall’App Store al momento dell’acquisto.</p></div></section>`,
    sections: [
      ['Incluso in Premium', ['Tutti gli strumenti di HOMI: gravidanza, neonato, bambino, organizzazione familiare, coppia, community.', 'Condiviso con l’altro genitore della famiglia.', 'Aura online con un abbonamento attivo, entro il limite di utilizzo del piano (non inclusa durante la prova).']],
      ['Sempre gratuito', ['Numeri e pagine di emergenza.', 'Avvisi ufficiali di richiamo dei prodotti.', 'Esportazione ed eliminazione dei tuoi dati.']],
      ['Rinnovo', ['L’abbonamento si rinnova automaticamente alla fine di ogni periodo.', 'Annulla in qualsiasi momento dalle impostazioni del tuo ID Apple, almeno 24 ore prima del rinnovo.', 'Se non annulli prima della fine della prova, viene addebitato il piano scelto.']],
    ],
    faq: [
      ['Quanto costa HOMI?', 'HOMI Premium costa 14,99 € al mese, 69,99 € per 6 mesi o 119,99 € all’anno, con prova gratuita di 3 giorni secondo idoneità.'],
      ['L’abbonamento copre entrambi i genitori?', 'Sì, un solo abbonamento è condiviso con l’altro genitore della famiglia.'],
      ['Come si annulla?', 'Dalle impostazioni del tuo ID Apple, in Abbonamenti, almeno 24 ore prima della data di rinnovo.'],
      ['Aura è inclusa durante la prova?', 'No: la prova dà accesso agli strumenti; Aura online richiede un abbonamento attivo.'],
    ] },
  { key: 'about', slug: 'about', name: 'Chi siamo', title: 'Chi siamo — HOMI, l’app per tutta la vita in famiglia',
    desc: 'HOMI è un’app francese per la famiglia che riunisce il monitoraggio di gravidanza, neonato e bambino, l’organizzazione della casa e Aura, un’assistente che non è una professionista sanitaria.',
    eyebrow: 'Chi siamo', h1: ['HOMI, in breve.', 'Cos’è, chi la pubblica.'], shot: 'accueil',
    lead: 'HOMI è un’app che riunisce gli strumenti della vita in famiglia in un unico spazio condiviso dalla famiglia: dalla contraccezione e dal desiderio di un figlio fino ai 10 anni di tuo figlio.',
    cta: [['Vedi le funzionalità', '{{P}}/features'], ['Contattaci', '{{P}}/contact']],
    sections: [
      ['Cos’è HOMI', ['Un’app per la famiglia: gravidanza, neonato, bambino, organizzazione della casa, coppia e community.', '{{TOOL_COUNT}} strumenti reali, su iPhone (App Store) e nel browser.', 'Disponibile in italiano, francese, inglese, spagnolo e tedesco.']],
      ['Come contattarci', ['Contatti: homixyz@gmail.com · Instagram: @homi_famille.', 'Informazioni sull’editore: pagina Note legali.']],
      ['I nostri principi', ['HOMI non è un dispositivo medico e non sostituisce un professionista sanitario.', 'Aura, l’assistente, non fa diagnosi e non calcola mai la dose di un farmaco.', 'I dati di una famiglia sono condivisi solo con i membri che invita.']],
    ],
    faq: [
      ['Che cos’è HOMI?', 'HOMI è un’app per la famiglia che riunisce il monitoraggio di gravidanza, neonato e bambino, l’organizzazione della casa (compiti, calendario, passaggio di consegne tra genitori) e un’assistente, Aura, in uno spazio condiviso dalla famiglia.'],
      ['Come posso contattare HOMI?', 'Via email a homixyz@gmail.com o tramite la pagina Contatti del sito. Le informazioni legali sull’editore si trovano nelle note legali.'],
      ['HOMI è uno strumento medico?', 'No. HOMI ti aiuta ad annotare e a organizzarti; non fa diagnosi e non sostituisce un professionista sanitario.'],
      ['Su quali dispositivi posso usare HOMI?', 'Su iPhone con l’app dell’App Store, e in qualsiasi browser recente su telefono o computer.'],
    ] },
];
