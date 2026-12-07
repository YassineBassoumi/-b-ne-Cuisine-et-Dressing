export function formatTND(value, decimals = 3) {
  const num = Number(value || 0)
  return `${num.toLocaleString('fr-TN', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  })} TND`
}

export function formatDateFR(isoDate) {
  if (!isoDate) return ''
  return new Date(isoDate).toLocaleDateString('fr-TN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  })
}

const UNITS = [
  '',
  'un',
  'deux',
  'trois',
  'quatre',
  'cinq',
  'six',
  'sept',
  'huit',
  'neuf',
  'dix',
  'onze',
  'douze',
  'treize',
  'quatorze',
  'quinze',
  'seize',
  'dix-sept',
  'dix-huit',
  'dix-neuf',
]

const TENS = [
  '',
  'dix',
  'vingt',
  'trente',
  'quarante',
  'cinquante',
  'soixante',
  'soixante-dix',
  'quatre-vingt',
  'quatre-vingt-dix',
]

function under100(n) {
  if (n < 20) return UNITS[n]
  const tens = Math.floor(n / 10)
  const unit = n % 10
  if (tens === 7 || tens === 9) {
    const base = TENS[tens - 1]
    const rem = 10 + unit
    if (tens === 7 && unit === 1) return `${base} et onze`
    return `${base}-${UNITS[rem]}`
  }
  if (unit === 0) return tens === 8 ? 'quatre-vingts' : TENS[tens]
  if (unit === 1 && tens !== 8) return `${TENS[tens]} et un`
  return `${TENS[tens]}-${UNITS[unit]}`
}

function under1000(n) {
  if (n < 100) return under100(n)
  const hundreds = Math.floor(n / 100)
  const rem = n % 100
  const prefix =
    hundreds === 1
      ? 'cent'
      : rem === 0
        ? `${UNITS[hundreds]} cents`
        : `${UNITS[hundreds]} cent`
  return rem === 0 ? prefix : `${prefix} ${under100(rem)}`
}

function intToFrench(n) {
  if (n === 0) return 'zéro'
  const parts = []
  const millions = Math.floor(n / 1_000_000)
  const rem = n % 1_000_000
  const thousands = Math.floor(rem / 1000)
  const units = rem % 1000
  if (millions) {
    parts.push(millions === 1 ? 'un million' : `${under1000(millions)} millions`)
  }
  if (thousands) {
    parts.push(thousands === 1 ? 'mille' : `${under1000(thousands)} mille`)
  }
  if (units) {
    parts.push(under1000(units))
  }
  return parts.join(' ')
}

export function tndToFrenchWords(amount) {
  const totalMillimes = Math.round(Math.max(0, Number(amount || 0)) * 1000)
  const dinars = Math.floor(totalMillimes / 1000)
  const millimes = totalMillimes % 1000
  const dinarLabel = dinars <= 1 ? 'Dinar' : 'Dinars'
  const raw = `${intToFrench(dinars)} ${dinarLabel}`
  const capitalized = raw.charAt(0).toUpperCase() + raw.slice(1)
  if (millimes === 0) return capitalized
  const millimeLabel = millimes === 1 ? 'Millime' : 'Millimes'
  return `${capitalized} et ${intToFrench(millimes)} ${millimeLabel}`
}
