/* CALENDARIO: qué juego toca cada día. Un día sin apuntar repite los que ya han salido, por orden. */
window.DIAS = {
  '2026-12-29': 'domino',
  '2026-12-30': 'pararrayos',
  '2026-12-31': 'gota',
  '2027-01-01': 'filo'
};
/* FICHA DE CADA JUEGO: el código está en ID.js y el cartel en img/ID_cartel.webp; se cargan cuando hacen falta */
window.JUEGOS = {
  domino: { name: 'Dominó', mood: '#ff7a4d', line: 'Empuja la primera ficha y mira hasta dónde llega la cadena.' },
  pararrayos: { name: 'Pararrayos', mood: '#6fa8ff', line: 'Pon antenas en los tejados y espera a que caiga el rayo.' },
  gota: { name: 'La gota', mood: '#ffb340', alto: .13, line: 'Echa monedas en las copas y sirve. Cobras las que se llenen hasta el borde.' },
  filo: { name: 'Al filo', mood: '#ff9a4a', alto: .62, line: 'Dales cuerda y que corran hacia el borde. Gana el que pare más cerca sin caerse.' }
};
/* A dónde van las notas que pone el jugador (formulario de Google; campo es el «entry.N» de su única pregunta) */
window.NOTAS = { url: 'https://docs.google.com/forms/d/e/1FAIpQLSeoQpIbmgPuLAamGIZgWvMy7jlDdy5VARWEx1g-C1gMiEZRQQ/formResponse', campo: 'entry.1297017507' };
