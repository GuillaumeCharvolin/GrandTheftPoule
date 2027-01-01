// Où le navigateur garde la sauvegarde (IndexedDB : elle peut dépasser ce que permet localStorage).
const BASE = 'grandtheftpoule', TABLE = 'sauvegardes';

function ouvrir(): Promise<IDBDatabase> {
  return new Promise((ok, ko) => {
    const r = indexedDB.open(BASE, 1);
    r.onupgradeneeded = () => r.result.createObjectStore(TABLE);
    r.onsuccess = () => ok(r.result);
    r.onerror = () => ko(r.error);
  });
}
async function faire<T>(mode: IDBTransactionMode, f: (t: IDBObjectStore) => IDBRequest<T>): Promise<T> {
  const db = await ouvrir();
  return new Promise((ok, ko) => { const r = f(db.transaction(TABLE, mode).objectStore(TABLE)); r.onsuccess = () => ok(r.result); r.onerror = () => ko(r.error); });
}

export interface Enregistrement { texte: string; jour: number; quand: string }
export const lireSauvegarde = (cle = 'aube'): Promise<Enregistrement | undefined> => faire('readonly', (t) => t.get(cle)).catch(() => undefined);
export const ecrireSauvegarde = (e: Enregistrement, cle = 'aube'): Promise<unknown> => faire('readwrite', (t) => t.put(e, cle)).catch(() => undefined);
export const effacerSauvegarde = (cle = 'aube'): Promise<unknown> => faire('readwrite', (t) => t.delete(cle)).catch(() => undefined);
