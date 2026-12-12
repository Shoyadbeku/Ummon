// O'zbekcha davlat nomlari -> world-atlas (Natural Earth) nomlari.
// Lug'at davlatlar.json da (Python skriptlari ham shu fayldan foydalanadi).
// Kalitlar kichik harfda, apostrof ' ko'rinishida. Ro'yxatda bo'lmasa, inglizcha nom to'g'ridan-to'g'ri ishlatiladi.
import lugat from './davlatlar.json';

export const DAVLAT_NOMLARI: Record<string, string> = lugat as Record<string, string>;

// Atlas nomi -> o'zbekcha yorliq (xaritada ko'rsatish uchun)
export const OZBEKCHA_YORLIQ: Record<string, string> = Object.entries(DAVLAT_NOMLARI).reduce(
  (acc, [uz, en]) => {
    if (!acc[en]) acc[en] = uz.replace(/(^|\s)\S/g, (m) => m.toUpperCase());
    return acc;
  },
  {
    'United States of America': 'AQSH',
    'United Kingdom': 'Buyuk Britaniya',
    'United Arab Emirates': 'BAA',
  } as Record<string, string>,
);
