import { createContext, useContext, useEffect, useState } from 'react';

const LanguageContext = createContext(null);

export const LANGUAGES = [
  { code: 'en', label: 'English', flag: '🇬🇧' },
  { code: 'ta', label: 'தமிழ்', flag: '🇮🇳' },
  { code: 'tg', label: 'Tanglish', flag: '🅣' },
];

export function LanguageProvider({ children }) {
  const [lang, setLang] = useState(() => localStorage.getItem('lang') || 'en');

  useEffect(() => {
    localStorage.setItem('lang', lang);
  }, [lang]);

  const labelOf = (code) => LANGUAGES.find((l) => l.code === code)?.label || 'English';

  return (
    <LanguageContext.Provider value={{ lang, setLang, languages: LANGUAGES, labelOf }}>
      {children}
    </LanguageContext.Provider>
  );
}

export const useLanguage = () => useContext(LanguageContext);
