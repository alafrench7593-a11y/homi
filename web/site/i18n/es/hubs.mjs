/** Download, Pricing and About pages (Spanish). Same facts as the French pages (web/site/hubs.mjs). */
export const HUBS = [
  { key: 'download', slug: 'download', name: 'Descargar HOMI', title: 'Descargar HOMI en el App Store (iPhone) | HOMI',
    desc: 'HOMI está disponible en el App Store para iPhone: descarga gratuita, suscripción Premium con 3 días de prueba sujetos a elegibilidad. También se puede usar en el navegador.',
    eyebrow: 'Descargar', h1: ['Descarga HOMI.', 'Disponible en el App Store.'], shot: 'accueil',
    lead: 'HOMI está disponible en iPhone desde el 28 de noviembre de 2026. La descarga es gratuita; tu cuenta y tus datos son los mismos en iPhone y en el navegador.',
    cta: [['Descargar en el App Store', '{{APPSTORE}}'], ['Abrir HOMI en el navegador', '/app']],
    sections: [
      ['En iPhone', ['Toca “Descargar en el App Store” y luego “Obtener”.', 'Inicia sesión con tu cuenta de HOMI o crea una.', 'Invita al otro progenitor desde la app: se une al hogar con un código.']],
      ['En Android y en el ordenador', ['HOMI funciona en las versiones recientes de Chrome, Edge, Firefox y Safari.', 'En Android, el menú del navegador ofrece “Añadir a pantalla de inicio”.']],
      ['Suscripción', ['La descarga es gratuita; HOMI Premium desbloquea todas las herramientas.', 'Precios y prueba gratuita: consulta la página de Precios; el precio cobrado es el que muestra el App Store.']],
    ],
    faq: [
      ['¿Está HOMI disponible en el App Store?', 'Sí, HOMI está disponible en el App Store para iPhone desde el 28 de noviembre de 2026, con descarga gratuita.'],
      ['¿Necesito una cuenta para usar HOMI?', 'Sí, una cuenta te permite recuperar tus datos en todos tus dispositivos y compartirlos con los miembros de tu hogar que invites.'],
    ] },
  { key: 'pricing', slug: 'pricing', name: 'Precios', title: 'Precios de HOMI Premium — mensual, 6 meses o anual, 3 días de prueba gratis',
    desc: 'Planes de HOMI Premium: 14,99 € al mes, 69,99 € por 6 meses o 119,99 € al año, con 3 días de prueba gratuita sujetos a elegibilidad. Una sola suscripción cubre todo el hogar.',
    eyebrow: 'Precios', h1: ['Una suscripción.', 'Toda la familia.'], shot: 'outils',
    lead: 'HOMI Premium desbloquea todas las herramientas, para ti y para el otro progenitor. La suscripción se gestiona a través del App Store y puede cancelarse en cualquier momento.',
    cta: [['Descargar en el App Store', '{{APPSTORE}}'], ['Ver las funciones', '{{P}}/features']],
    extra: `<section class="chapter tight" aria-labelledby="t-plans"><div class="wrap"><h2 id="t-plans" class="h2">Los planes</h2><ul class="plans">
<li class="card plan plan-best"><p class="plan-badge">El más ventajoso</p><h3>Anual</h3><p class="plan-price">119,99 €<span> / año</span></p><p class="plan-eq">unos 10 € al mes, −33 % frente al mensual</p></li>
<li class="card plan"><h3>6 meses</h3><p class="plan-price">69,99 €<span> / 6 meses</span></p><p class="plan-eq">unos 11,67 € al mes, −22 %</p></li>
<li class="card plan"><h3>Mensual</h3><p class="plan-price">14,99 €<span> / mes</span></p><p class="plan-eq">sin permanencia</p></li>
</ul><p class="fine">3 días de prueba gratuita en todos los planes, sujetos a las condiciones de elegibilidad del App Store. Precios en euros con IVA incluido; fuera de la zona euro, y en todos los casos, el precio cobrado es el que muestra el App Store en el momento de la compra.</p></div></section>`,
    sections: [
      ['Incluido en Premium', ['Todas las herramientas de HOMI: embarazo, bebé, niño, organización familiar, pareja, comunidad.', 'Compartido con el otro progenitor del hogar.', 'Aura en línea con una suscripción activa, dentro del límite de uso del plan (no incluida durante la prueba).']],
      ['Siempre gratis', ['Números y páginas de emergencia.', 'Alertas oficiales de retirada de productos.', 'Exportación y eliminación de tus datos.']],
      ['Renovación', ['La suscripción se renueva automáticamente al final de cada periodo.', 'Cancélala en cualquier momento en los ajustes de tu ID de Apple, al menos 24 horas antes de la renovación.', 'Si no cancelas antes de que termine la prueba, se cobra el plan elegido.']],
    ],
    faq: [
      ['¿Cuánto cuesta HOMI?', 'HOMI Premium cuesta 14,99 € al mes, 69,99 € por 6 meses o 119,99 € al año, con 3 días de prueba gratuita sujetos a elegibilidad.'],
      ['¿La suscripción cubre a los dos padres?', 'Sí, una sola suscripción se comparte con el otro progenitor del hogar.'],
      ['¿Cómo cancelo?', 'En los ajustes de tu ID de Apple, en Suscripciones, al menos 24 horas antes de la fecha de renovación.'],
      ['¿Está incluida Aura durante la prueba?', 'No: la prueba da acceso a las herramientas; Aura en línea requiere una suscripción activa.'],
    ] },
  { key: 'about', slug: 'about', name: 'Sobre HOMI', title: 'Sobre HOMI — la app para toda la vida familiar',
    desc: 'HOMI es una app familiar francesa que reúne el seguimiento del embarazo, del bebé y del niño, la organización del hogar y Aura, una asistente que no es una profesional sanitaria.',
    eyebrow: 'Sobre HOMI', h1: ['HOMI, en pocas palabras.', 'Qué es y quién la publica.'], shot: 'accueil',
    lead: 'HOMI es una app que reúne las herramientas de la vida familiar en un único espacio compartido por el hogar: desde la anticoncepción y el deseo de tener un bebé hasta los 10 años de tu hijo.',
    cta: [['Ver las funciones', '{{P}}/features'], ['Contactar', '{{P}}/contact']],
    sections: [
      ['Qué es HOMI', ['Una app familiar: embarazo, bebé, niño, organización del hogar, pareja y comunidad.', '{{TOOL_COUNT}} herramientas reales, en iPhone (App Store) y en el navegador.', 'Disponible en francés, inglés, español, alemán e italiano.']],
      ['Contacto', ['Contacto: homixyz@gmail.com · Instagram: @homi_famille.', 'Información sobre el editor: página de Aviso legal.']],
      ['Nuestros principios', ['HOMI no es un producto sanitario y no sustituye a un profesional sanitario.', 'Aura, la asistente, no hace diagnósticos y nunca calcula una dosis de medicamento.', 'Los datos de una familia solo se comparten con los miembros del hogar que invita.']],
    ],
    faq: [
      ['¿Qué es HOMI?', 'HOMI es una app familiar que reúne el seguimiento del embarazo, del bebé y del niño, la organización del hogar (tareas, agenda, relevo entre padres) y una asistente, Aura, en un espacio compartido por la familia.'],
      ['¿Cómo contacto con HOMI?', 'Por correo electrónico en homixyz@gmail.com o a través de la página de contacto del sitio web. La información legal sobre el editor figura en el aviso legal.'],
      ['¿Es HOMI una herramienta médica?', 'No. HOMI te ayuda a anotar y a organizarte; no hace diagnósticos y no sustituye a un profesional sanitario.'],
      ['¿En qué dispositivos puedo usar HOMI?', 'En iPhone con la app del App Store, y en cualquier navegador reciente de un teléfono o un ordenador.'],
    ] },
];
