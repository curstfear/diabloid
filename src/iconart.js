// Рисованные иконки. art(имя) возвращает HTML-строку с картинкой, размер задаёт font-size (1em x 1em)
import { ICONS } from './icons.js';
export const art = n => `<svg class="i" viewBox="0 0 512 512" aria-hidden="true"><path d="${ICONS[n] || ICONS['rune-stone']}"/></svg>`;
