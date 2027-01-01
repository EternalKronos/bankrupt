/* Número de esta versión del juego. Cada parche sube v en uno; las notas salen al abrir después de actualizar.
   Al sacar otra, la que había pasa entera a la cabeza de «antes» (con quedarse las cinco últimas basta): quien se salta una versión ve también lo de esa.
   img es opcional: una foto de juego/img para la ficha; si ninguna de las que se enseñan la tiene, sale el cartel del juego de hoy. */
window.VERSION = {
  v: 18, titulo: 'Listo el juego del 2 de enero',
  notas: ['Se estrena a medianoche', 'Este tiene más que pensar: cada partida es distinta'],
  antes: [
    { v: 17, titulo: 'La caja ya no se vacía', notas: ['Lo que guardas se queda de un día para otro', 'Te devolvemos lo que tenías al cerrar los días anteriores'] },
    { v: 16, titulo: 'Retoques', img: 'nov_portadas.webp', notas: ['Las portadas abren también en móviles con el sistema sin actualizar', 'El título se lee mejor en la ventana de la tragaperras'] },
    { v: 15, titulo: 'Cada juego, su portada', img: 'nov_portadas.webp', notas: ['Títulos hechos con piezas del propio juego. Tócalos', 'Se entra por la ventana de la tragaperras, sin cortes', 'Cada juego tiene su música'] },
    { v: 14, titulo: 'La entrada, otra vez', img: 'nov_castillo.webp', notas: ['La película, a la resolución de tu pantalla', 'La moneda bota, gira y choca con su peso', 'El castillo de naipes cae carta a carta'] },
    { v: 13, titulo: 'Todo más nítido', notas: ['Los juegos y el menú se ven a la resolución de tu pantalla', 'Tragaperras y carteles con más detalle'] }
  ]
};
