// Los 24 dibujos de las fichas del solitario, en SVG.
// Trazo grueso y oscuro, formas distintas entre sí: se reconocen por la silueta, no solo por el color.
// Cada dibujo lleva su brillo y su sombra para que la ficha se vea tallada y pintada, no plana.

const T = '#2B2233'; // tinta del trazo

const BRILLO = 'stroke="#fff" stroke-opacity=".85" stroke-width="2.2"'; // reflejo de luz
const SOMBRA = 'stroke="none" fill="#2B2233" fill-opacity=".16"'; // lado en sombra
const FINO = 'stroke-width="1.800"';

const DIBUJOS = {
  mango: `
    <path d="M13 31c-3-9 3-20 14-21 8 0 13 6 12 14-1 10-10 16-18 14-4-1-7-3-8-7z" fill="#F8AA22"/>
    <path d="M37 18c2 8-3 16-11 19 7 0 12-5 13-13 0-2-1-4-2-6z" stroke="none" fill="#E2502B" fill-opacity=".6"/>
    <path d="M17.500 25.500c1-5 4-8.500 8.500-9.500" ${BRILLO}/>
    <path d="M27 10c0-3 1-5 3-6"/>
    <path d="M30 7c3-3 8-3 11 0-3 3-8 3-11 0z" fill="#5FA83B"/>`,
  banano: `
    <path d="M9 13c1 15 13 26 29 24 3 0 4-3 2-4-12-2-20-10-23-21 0-3-8-3-8 1z" fill="#F9D548"/>
    <path d="M11 20c3 10 12 17 25 16.500-9-.500-18-6-22-15z" ${SOMBRA}/>
    <path d="M9.500 12.500l2.500-5 4.500 3.500" fill="#7A5A2B"/>
    <path d="M36.500 33.500l3.500 1" stroke-width="3.400"/>
    <path d="M15 17c3 8 8 13 16 15" ${BRILLO}/>`,
  aguacate: `
    <path d="M24 5c-6 0-9 6-10 12-1 5-5 8-5 14 0 7 7 12 15 12s15-5 15-12c0-6-4-9-5-14-1-6-4-12-10-12z" fill="#5F9A33"/>
    <path d="M24 12c-4 0-5 4-6 8-1 5-4 7-4 11 0 5 5 7 10 7s10-2 10-7c0-4-3-6-4-11-1-4-2-8-6-8z" fill="#E8F0B4" ${FINO}/>
    <circle cx="24" cy="30" r="6" fill="#8A5A2B"/>
    <path d="M21.500 28c.500-1.500 1.500-2.300 3-2.500" ${BRILLO}/>`,
  fresa: `
    <path d="M9 20c0-6 6-8 15-8s15 2 15 8c0 10-7 19-15 24-8-5-15-14-15-24z" fill="#E5463B"/>
    <path d="M36 17c1 9-4 18-12 24 8-4 14-12 15-21 0-1-1-2-3-3z" ${SOMBRA}/>
    <path d="M13 13l6 5 5-7 5 7 6-5-3-7H16z" fill="#5FA83B"/>
    <path d="M17 26v.100M24 24v.100M31 26v.100M20.500 32v.100M27.500 32v.100M24 38v.100" stroke="#FFF2C4" stroke-width="3"/>
    <path d="M13.500 21c.300 3 1.300 6 3 9" ${BRILLO}/>`,
  limon: `
    <circle cx="24" cy="24" r="19" fill="#86C13C"/>
    <circle cx="24" cy="24" r="13.500" fill="#F3F8C4" stroke-width="2"/>
    <path d="M24 10.500v27M12.300 17.250l23.400 13.500M12.300 30.750l23.400-13.500" stroke-width="2"/>
    <circle cx="24" cy="24" r="2.200" fill="#F3F8C4" ${FINO}/>
    <path d="M9.500 19c1.500-5 5-8.500 10-10" ${BRILLO}/>`,
  uvas: `
    <path d="M24 13V5"/>
    <path d="M24 8c2-4 7-5 11-3-1 4-6 6-11 3z" fill="#5FA83B"/>
    <circle cx="13.500" cy="18.500" r="5.800" fill="#8552B5"/>
    <circle cx="24" cy="18.500" r="5.800" fill="#8552B5"/>
    <circle cx="34.500" cy="18.500" r="5.800" fill="#8552B5"/>
    <circle cx="18.800" cy="28" r="5.800" fill="#8552B5"/>
    <circle cx="29.200" cy="28" r="5.800" fill="#8552B5"/>
    <circle cx="24" cy="37.500" r="5.800" fill="#8552B5"/>
    <path d="M11.500 16.500v.100M22 16.500v.100M32.500 16.500v.100M16.800 26v.100M27.200 26v.100M22 35.500v.100" stroke="#fff" stroke-opacity=".85" stroke-width="2.600"/>`,
  pina: `
    <ellipse cx="24" cy="31" rx="11.500" ry="13" fill="#F4B92D"/>
    <path d="M31 21c5 5 6 14 1 21 5-3 5-16-1-21z" ${SOMBRA}/>
    <path d="M16 23l14 18M32 23L18 41M13.500 30l8 11M34.500 30l-8 11M21 19l12 15M27 19L15 34" stroke-width="1.700"/>
    <path d="M24 19l-4-5-7-2 6-2-3-6 8 4 8-4-3 6 6 2-7 2z" fill="#4E9A3A"/>
    <path d="M24 17v-8" stroke="#2F6E25" ${FINO}/>`,
  sandia: `
    <path d="M4 15h40a20 20 0 0 1-40 0z" fill="#3F8E33"/>
    <path d="M8.500 15h31a15.500 15.500 0 0 1-31 0z" fill="#F4F7D2" stroke="none"/>
    <path d="M11 15h26a13 13 0 0 1-26 0z" fill="#EE574C" stroke-width="2"/>
    <path d="M18 19.500v.100M24 23.500v.100M30 19.500v.100" stroke-width="3.400"/>
    <path d="M14 17.500c1 3 3 5.500 6 7" ${BRILLO}/>`,
  cafe: `
    <path d="M17 11c-2-3 2-4 0-7M26 11c-2-3 2-4 0-7" stroke-width="2.200"/>
    <ellipse cx="22" cy="40" rx="19" ry="4.500" fill="#FFFDF8"/>
    <path d="M9 17h25v8a11 11 0 0 1-11 11h-3A11 11 0 0 1 9 25z" fill="#FFFDF8"/>
    <path d="M9 17h25v4.500H9z" fill="#6B4222"/>
    <path d="M34 21h2a4.500 4.500 0 0 1 0 9h-3"/>
    <path d="M9 26h25" stroke="#2548B8" stroke-width="2.400"/>
    <path d="M13 28c.500 2.500 2 4.500 4 5.500" ${BRILLO}/>`,
  arepa: `
    <path d="M4 26v5c0 6.500 9 11.500 20 11.500S44 37.500 44 31v-5" fill="#D29A3A"/>
    <ellipse cx="24" cy="25" rx="20" ry="11.500" fill="#F7E4A8"/>
    <path d="M12 21l7 6M19 18l9 8M28 18l8 7" stroke="#B9822F" stroke-width="2.200"/>
    <path d="M19 25.500l6-2.500 5 3-6 2.500z" fill="#FFF07A" stroke-width="2"/>
    <path d="M8 34c5 4 12 5 19 5" stroke="#fff" stroke-opacity=".5" stroke-width="2"/>`,
  sol: `
    <path d="M24 3v7M24 38v7M3 24h7M38 24h7M9.200 9.200l4.900 4.900M33.900 33.900l4.900 4.900M9.200 38.800l4.900-4.900M33.900 14.100l4.900-4.900" stroke-width="3.200"/>
    <circle cx="24" cy="24" r="10" fill="#FAC62A"/>
    <path d="M30 20c2 4 0 9-5 11 6 0 9-6 5-11z" stroke="none" fill="#E8862A" fill-opacity=".55"/>
    <path d="M18.500 22c.500-2.500 2.500-4.500 5-5" ${BRILLO}/>`,
  luna: `
    <path d="M30 5a19 19 0 1 0 13 26A15.500 15.500 0 0 1 30 5z" fill="#F6E28E"/>
    <circle cx="17" cy="22" r="2.600" fill="#E5C95C" ${FINO}/>
    <circle cx="23" cy="34" r="3.400" fill="#E5C95C" ${FINO}/>
    <circle cx="12.500" cy="32" r="1.500" fill="#E5C95C" stroke-width="1.500"/>
    <path d="M39 10v6M36 13h6M43.500 21v.100" stroke-width="2.400"/>`,
  flor: `
    <path d="M24 30v15"/>
    <path d="M24 40c4-5 8-5 11-4-2 5-7 6-11 4z" fill="#5FA83B"/>
    <path d="M24 42c-3-4-7-4-9-3 2 4 6 5 9 3z" fill="#5FA83B"/>
    <circle cx="24" cy="9" r="6.200" fill="#F28AB2"/>
    <circle cx="33.500" cy="15.900" r="6.200" fill="#F28AB2"/>
    <circle cx="29.900" cy="27" r="6.200" fill="#F28AB2"/>
    <circle cx="18.100" cy="27" r="6.200" fill="#F28AB2"/>
    <circle cx="14.500" cy="15.900" r="6.200" fill="#F28AB2"/>
    <circle cx="24" cy="19" r="5" fill="#FAC62A"/>
    <path d="M21.500 7c.800-1.200 1.800-1.800 3-2M12 14c.600-1.300 1.600-2.100 2.800-2.400" ${BRILLO}/>`,
  casa: `
    <path d="M32 12V6h5v10" fill="#C9C2B4"/>
    <path d="M10 24h28v19H10z" fill="#FFF1D2"/>
    <path d="M4 25L24 6l20 19z" fill="#D8553D"/>
    <path d="M24 9l14 13h-5L24 13.500z" ${SOMBRA}/>
    <path d="M14.500 30h6.500v6.500h-6.500z" fill="#A9D4F7" stroke-width="2"/>
    <path d="M26 43V31h8v12" fill="#7A4A21"/>
    <path d="M31.500 37.500v.100" stroke="#F9D548" stroke-width="2.800"/>`,
  llave: `
    <path d="M23 24h21M36 24v8M43 24v6" stroke-width="3.600"/>
    <circle cx="14" cy="24" r="10" fill="#EFBB3A"/>
    <path d="M21 20c1.500 5-1 10-6 12 6 0 9-6 6-12z" ${SOMBRA}/>
    <circle cx="14" cy="24" r="3.500" fill="#FFF9EC" stroke-width="2"/>
    <path d="M7.500 21c.800-2.500 2.500-4.300 5-5" ${BRILLO}/>`,
  corazon: `
    <path d="M24 42C9 31 5 24 5 17a9.500 9.500 0 0 1 19-3 9.500 9.500 0 0 1 19 3c0 7-4 14-19 25z" fill="#E5463B"/>
    <path d="M40 14c2 8-3 15-16 25 12-8 18-14 18-22 0-1-1-2-2-3z" ${SOMBRA}/>
    <path d="M10 17c0-3 1.500-5 4.500-5.500" ${BRILLO}/>`,
  estrella: `
    <path d="M24 5l5.300 13.200 14.200 1-10.900 9.100 3.400 13.800L24 34.500l-12 7.600 3.400-13.800L4.500 19.200l14.200-1z" fill="#FAC62A"/>
    <path d="M24 5l5.300 13.200 14.200 1-10.900 9.100 3.400 13.800L24 34.500z" stroke="none" fill="#E8862A" fill-opacity=".4"/>
    <path d="M24 5v29.500M4.500 19.200l19.500 6M43.500 19.200L24 25" stroke-width="1.400" stroke-opacity=".55"/>`,
  pajaro: `
    <path d="M19 37v7M26 37v7"/>
    <path d="M11 27L3 20v12z" fill="#3D7CC9"/>
    <ellipse cx="22" cy="28" rx="13" ry="10" fill="#5B9BE0"/>
    <path d="M12 30c3 6 12 8 19 4-3 5-15 6-19-4z" stroke="none" fill="#FFF3D6"/>
    <circle cx="33" cy="17" r="7.500" fill="#5B9BE0"/>
    <path d="M39.500 14l7 3-7 3z" fill="#F28C28"/>
    <circle cx="34" cy="15.500" r="2.300" fill="#fff" stroke-width="1.500"/>
    <path d="M34.500 15.500v.100" stroke-width="2.400"/>
    <path d="M15 24c3-2 8-2 12 1-2 4-8 5-12-1z" fill="#3D7CC9" stroke-width="2"/>`,
  mariposa: `
    <path d="M24 23C21 9 7 5 5 14c-1 7 8 12 19 9z" fill="#F28C28"/>
    <path d="M24 23c3-14 17-18 19-9 1 7-8 12-19 9z" fill="#F28C28"/>
    <path d="M24 24c-9 1-15 6-13 13 3 6 12 1 13-13z" fill="#F8C24A"/>
    <path d="M24 24c9 1 15 6 13 13-3 6-12 1-13-13z" fill="#F8C24A"/>
    <circle cx="12.500" cy="14.500" r="2.800" fill="#FFF3D6" stroke-width="1.600"/>
    <circle cx="35.500" cy="14.500" r="2.800" fill="#FFF3D6" stroke-width="1.600"/>
    <path d="M16 33v.100M32 33v.100" stroke-width="3.400"/>
    <path d="M24 14v27" stroke-width="4.400"/>
    <path d="M24 14c-1-4-3-7-6-8M24 14c1-4 3-7 6-8" stroke-width="2"/>`,
  pez: `
    <path d="M3 24c6-10 18-13 28-5l12-9v28l-12-9c-10 8-22 5-28-5z" fill="#3DB6A7"/>
    <path d="M7 26c6 6 15 7 23 2-7 8-18 6-23-2z" ${SOMBRA}/>
    <path d="M17 14c2-4 6-5 9-4l-2 6" fill="#2E968A"/>
    <circle cx="11" cy="22" r="2.500" fill="#fff" stroke-width="1.500"/>
    <path d="M11.300 22v.100" stroke-width="2.400"/>
    <path d="M19 17c3 4 3 10 0 14M25 19c2 3 2 7 0 10" stroke-width="2"/>
    <path d="M36 17v14" stroke-width="1.600" stroke-opacity=".6"/>`,
  gato: `
    <path d="M8 6l9 8c4-2 10-2 14 0l9-8v20c0 9-7 16-16 16S8 35 8 26z" fill="#B9BFCB"/>
    <path d="M11 11l5 4.500-5 3zM37 11l-5 4.500 5 3z" fill="#F4A7C0" stroke="none"/>
    <path d="M20 14.500l1.500 4M24 14v4M28 14.500l-1.500 4" stroke-width="1.700"/>
    <path d="M18 23v4M30 23v4" stroke-width="3.400"/>
    <path d="M21.500 31h5l-2.500 3z" fill="#F08DB2" stroke-width="2"/>
    <path d="M24 34c-1 2.500-3 3-5 2M24 34c1 2.500 3 3 5 2" stroke-width="1.700"/>
    <path d="M2 28l9 2M2 35l9-1.500M46 28l-9 2M46 35l-9-1.500" stroke-width="1.800"/>`,
  perro: `
    <path d="M12 12c2-5 7-7 12-7s10 2 12 7v14c0 10-5 17-12 17s-12-7-12-17z" fill="#DFAB69"/>
    <path d="M13 9C6 8 3 14 4 23c1 6 6 7 9 2z" fill="#7A4A21"/>
    <path d="M35 9c7-1 10 5 9 14-1 6-6 7-9 2z" fill="#7A4A21"/>
    <path d="M26 6c3 2 4 6 3.500 12-2-4-4-8-3.500-12z" stroke="none" fill="#FFF3D6"/>
    <ellipse cx="24" cy="32" rx="7.500" ry="6.500" fill="#FFF3D6" stroke-width="2"/>
    <path d="M20.500 28.500h7L24 33z" fill="#2B2233"/>
    <path d="M24 33v3" stroke-width="2"/>
    <path d="M18.500 19v.100M29.500 19v.100" stroke-width="3.800"/>`,
  sombrero: `
    <ellipse cx="24" cy="33" rx="21.500" ry="7.500" fill="#F5E6BC"/>
    <path d="M6 33c4 3.500 11 5 18 5s14-1.500 18-5" stroke-width="1.600"/>
    <path d="M9 30.500l3 2 3-2.500 3 3 3-2.500M27 31l3 2 3-3 3 2.500 3-2" stroke-width="1.700"/>
    <path d="M12.500 32c0-13 4-21 11.500-21s11.500 8 11.500 21c-7 3-16 3-23 0z" fill="#F5E6BC"/>
    <path d="M13 26c7 3 15 3 22 0" stroke-width="4.600"/>
    <path d="M14.500 20c6 2.500 13 2.500 19 0M17 14.500c4.500 2 9.500 2 14 0" stroke-width="2"/>`,
  paraguas: `
    <path d="M24 7V3M24 25v15a4.500 4.500 0 0 1-9 0"/>
    <path d="M3 26a21 20 0 0 1 42 0c-3.500-3.500-7-3.500-10.500 0-3.500-3.500-7-3.500-10.500 0-3.500-3.500-7-3.500-10.500 0-3.500-3.500-7-3.500-10.500 0z" fill="#6B79DE"/>
    <path d="M24 6c-5 4-9 11-10.500 20 3.500-3.500 7-3.500 10.500 0z" stroke="none" fill="#F4C64A"/>
    <path d="M24 6c-5 4-9 11-10.500 20M24 6c5 4 9 11 10.500 20M24 6v20" stroke-width="1.800"/>
    <path d="M8 19c1.500-4 4.500-7.500 8.500-9.500" ${BRILLO}/>`,
};

/** SVG del dibujo de una ficha (texto). */
export function dibujoFicha(tipo) {
  const d = DIBUJOS[tipo] || '<circle cx="24" cy="24" r="14"/>';
  return `<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false"><g fill="none" stroke="${T}" stroke-width="2.700" stroke-linecap="round" stroke-linejoin="round">${d}</g></svg>`;
}

export const TIPOS_DIBUJADOS = Object.keys(DIBUJOS);
