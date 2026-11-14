// One place for the facts every section repeats. The JSON-LD in Layout.astro carries its own copy on purpose,
// so a change here never silently changes the structured data.
export const site = {
  name: 'Hair by Marie',
  bookingUrl: 'https://www.sredime.hr/zagreb/salon-hair-by-marie',
  phoneHref: 'tel:+385919307334',
  phoneLabel: '+385 91 930 7334',
  instagramUrl: 'https://www.instagram.com/hair__by__marie__/',
  mapsUrl: 'https://maps.google.com/?q=Vukomerec+36,+10000+Zagreb',
};

export const navLinks = [
  { href: '#usluge', label: 'Usluge' },
  { href: '#galerija', label: 'Naši radovi' },
  { href: '#cjenik', label: 'Cjenik' },
  { href: '#o-nama', label: 'Salon' },
  { href: '#kontakt', label: 'Kontakt' },
];
