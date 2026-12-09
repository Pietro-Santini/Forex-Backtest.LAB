// Regola unica risoluzione strategia (MSG-0104/0106/0108) - mirror di strategia_nome.py
// Ordine storico dell'app, INTATTO: vedi la nota in strategia_nome.py. Non erano le chiavi da
// cambiare, erano i valori da rifiutare.
export const STRATEGIA_CAMPI = [
  'strategy','strategiaNome','strategia','nomeStrategia','nomeRegola','nome',
  'nome_formazione','regola','formazione','nomeFormazione','bosNome'
];
export const VALORI_TIPO_ORDINE = new Set([
  'market','market_execution','limit','stop','stop_limit','stop limit','stoplimit',
  'instant','pending','buy','sell','buy_limit','sell_limit','buy_stop','sell_stop','ordine','order'
]);
// Parole contenitore: non sono nomi di strategia da nessuna chiave. Vedi la nota in
// strategia_nome.py: le chiavi generiche restano, la difesa sta nei valori.
export const VALORI_GENERICI = new Set(['setup','segnale','signal','trade','operazione','posizione','position','strategia','strategy','regola','rule','formazione','formation','nome','name']);
export const VALORI_ORIGINE_MANUALE = new Set(['manuale','manual','manually','manual trade','manual_trade']);
const ND = new Set(['dato non disponibile','n/a','na','none','null','non disponibile','unknown','non attribuita','non_attribuita','-','--','---']);
const ORIGINE_CAMPI = ['origine','origin','source','fonte_apertura','fonte'];

function norm(v){ return String(v ?? '').trim(); }
function low(v){ return norm(v).toLowerCase(); }
function eNdOTipo(s){ const lo=s.toLowerCase(); return ND.has(lo) || VALORI_TIPO_ORDINE.has(lo) || VALORI_GENERICI.has(lo); }
function eManuale(s){ return VALORI_ORIGINE_MANUALE.has(s.toLowerCase()); }
function testoStrategia(v){
  if(v==null || typeof v === 'object') return '';
  const s = norm(v);
  if(!s) return '';
  if(eNdOTipo(s) || eManuale(s)) return '';
  return s;
}
function daDictStrategia(v){
  for(const k of ['nome_formazione','tecnica','name','nomeStrategia','strategy','strategiaNome']){
    const s = testoStrategia(v?.[k]);
    if(s) return s;
  }
  return '';
}
function origineDaValore(v){
  const s = norm(v); if(!s) return '';
  const lo = s.toLowerCase();
  if(VALORI_ORIGINE_MANUALE.has(lo)) return 'manuale';
  if(['bot','ea','robot','algo','algoritmo','demo','demo_sale'].includes(lo)) return 'bot';
  if(['sala_segnali','sala segnali','signal_room','sala','segnali'].includes(lo)) return 'sala_segnali';
  if(['ponte','bridge','copy','copytrade'].includes(lo)) return 'ponte';
  return '';
}
export function rilevaOrigine(fonte, profondita=0){
  if(!fonte || typeof fonte !== 'object' || profondita > 3) return '';
  for(const k of ORIGINE_CAMPI){ const o=origineDaValore(fonte[k]); if(o) return o; }
  for(const k of ['nome','nomeFormazione','formazione']){
    const v = fonte[k];
    if(v==null || typeof v === 'object') continue;
    if(eManuale(norm(v))) return 'manuale';
  }
  if(fonte.tgAMano === true){
    if(fonte.tgSala || fonte.tgGruppo || fonte.tgSegnaleId) return 'sala_segnali';
    return 'manuale';
  }
  if(fonte.tgSala || fonte.tgGruppo || fonte.tgSegnaleId) return 'sala_segnali';
  const magic = fonte.mt5Magic ?? fonte.magic;
  if(magic != null){
    const m = Number(magic);
    if(Number.isFinite(m) && m !== 0) return 'bot';
  }
  for(const k of ['segnale','meta','signal']){
    const vv = fonte[k];
    if(vv && typeof vv === 'object'){ const o=rilevaOrigine(vv, profondita+1); if(o) return o; }
  }
  return '';
}
export function risolviNomeStrategia(fonte, profondita=0){
  if(!fonte || typeof fonte !== 'object' || profondita > 3) return '';
  for(const k of STRATEGIA_CAMPI){
    const v = fonte[k];
    if(v && typeof v === 'object' && !Array.isArray(v)){
      if(k === 'strategia'){ const s = daDictStrategia(v); if(s) return s; }
      continue;
    }
    const s = testoStrategia(v);
    if(s) return s;
  }
  for(const k of ['segnale','meta','signal']){
    const vv = fonte[k];
    if(vv && typeof vv === 'object'){ const s=risolviNomeStrategia(vv, profondita+1); if(s) return s; }
  }
  return '';
}
export function risolviStrategiaInfo(fonte){
  const nome = risolviNomeStrategia(fonte,0);
  const origine = rilevaOrigine(fonte,0);
  let motivo_mancante = '';
  if(!nome){
    if(origine === 'manuale') motivo_mancante = 'origine manuale, nessun nome formazione registrato';
    else if(origine) motivo_mancante = `origine ${origine}, nessun nome formazione registrato`;
    else motivo_mancante = 'nessun campo strategia riconosciuto nei dati';
  }
  return {nome, origine, motivo_mancante};
}
export function etichettaStrategia(fonte){
  const info = risolviStrategiaInfo(fonte);
  if(info.nome) return info.nome;
  if(info.origine === 'manuale') return 'Manuale (apertura a mano)';
  if(info.origine) return `non determinabile (${info.origine})`;
  return 'non determinabile (fonte non registrata)';
}
