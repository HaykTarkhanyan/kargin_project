/**
 * Eastern Armenian transliteration to Latin and Cyrillic (phonetic, for search indexing).
 *
 * Rules applied in order:
 *   1. Digraphs (ու, և) — must precede single-char mappings.
 *   2. Single-character mappings.
 * Non-Armenian characters pass through unchanged (lowercased). Both schemes are
 * approximate/phonetic (Armenian has sounds with no exact Latin/Cyrillic letter);
 * fuzzy matching in search.ts bridges the small gaps.
 */

interface Scheme {
  digraphs: Array<[string, string]>;
  single: Record<string, string>;
}

const LATIN: Scheme = {
  digraphs: [["ու", "u"], ["և", "ev"]],
  single: {
    ա: "a", բ: "b", գ: "g", դ: "d", ե: "e", զ: "z", է: "e", ը: "", թ: "t", ժ: "zh",
    ի: "i", լ: "l", խ: "kh", ծ: "ts", կ: "k", հ: "h", ձ: "dz", ղ: "gh", ճ: "ch", մ: "m",
    յ: "y", ն: "n", շ: "sh", ո: "o", չ: "ch", պ: "p", ջ: "j", ռ: "r", ս: "s", վ: "v",
    տ: "t", ր: "r", ց: "ts", ւ: "v", փ: "p", ք: "k", օ: "o", ֆ: "f",
  },
};

const CYRILLIC: Scheme = {
  digraphs: [["ու", "у"], ["և", "ев"]],
  single: {
    ա: "а", բ: "б", գ: "г", դ: "д", ե: "е", զ: "з", է: "э", ը: "", թ: "т", ժ: "ж",
    ի: "и", լ: "л", խ: "х", ծ: "ц", կ: "к", հ: "г", ձ: "дз", ղ: "г", ճ: "ч", մ: "м",
    յ: "й", ն: "н", շ: "ш", ո: "о", չ: "ч", պ: "п", ջ: "дж", ռ: "р", ս: "с", վ: "в",
    տ: "т", ր: "р", ց: "ц", ւ: "в", փ: "п", ք: "к", օ: "о", ֆ: "ф",
  },
};

/** The scheme as a table by character code: every text of the archive goes through this
 *  twice before the first search, and a lookup by string cost four times as much. */
function table({ digraphs, single }: Scheme) {
  const one: (string | undefined)[] = [];
  for (const [ch, tr] of Object.entries(single)) one[ch.charCodeAt(0)] = tr;
  const pairs = new Map<number, Array<[second: number, tr: string]>>();
  for (const [arm, tr] of digraphs) {
    if (arm.length === 1) one[arm.charCodeAt(0)] = tr;               // և is one character
    else pairs.set(arm.charCodeAt(0), [...(pairs.get(arm.charCodeAt(0)) ?? []), [arm.charCodeAt(1), tr]]);
  }
  return { one, pairs };
}
const TABLES = new Map<Scheme, ReturnType<typeof table>>([[LATIN, table(LATIN)], [CYRILLIC, table(CYRILLIC)]]);

function transliterate(s: string, scheme: Scheme): string {
  const input = s.normalize("NFC").toLowerCase();
  const { one, pairs } = TABLES.get(scheme)!;
  let out = "";
  for (let i = 0; i < input.length; i++) {
    const code = input.charCodeAt(i);
    const pair = pairs.get(code)?.find(([second]) => second === input.charCodeAt(i + 1));
    if (pair) { out += pair[1]; i++; }
    else out += one[code] ?? input[i];
  }
  return out;
}

/** Armenian → Latin (e.g. "տոռմուզ" → "tormuz"). */
export function romanize(s: string): string {
  return transliterate(s, LATIN);
}

/** Armenian → Russian-Cyrillic (e.g. "տոռմուզ" → "тормуз"). */
export function cyrillize(s: string): string {
  return transliterate(s, CYRILLIC);
}
