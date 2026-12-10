# scenes

Deklarativ scene JSON ni render qiluvchi Scene Engine shu paketda bo'ladi.
MVP bosqichida skelet.

Mualliflar uchun to'liq qo'llanma: [`docs/scene-guide.md`](../../docs/scene-guide.md).

## Scene formati v1

Manba: `packages/content-schema/schemas/scene.schema.json` (JSON Schema).
TypeScript tiplari va runtime validator: `apps/web/src/lib/scenes/`
(`types.ts`, `validate.ts`; keyinchalik workspace paketga ko'chadi).

```json
{
  "id": "variable-scene",
  "actors": [{ "id": "quti", "type": "box", "label": "Quti" }],
  "steps": [
    {
      "caption": "Bo‘sh quti turadi.",
      "do": [{ "type": "show", "actor": "quti" }]
    },
    {
      "caption": "Qutiga 5 tushadi.",
      "do": [{ "type": "set", "actor": "quti", "value": 5 }]
    },
    {
      "caption": "Quti eslab qoladi.",
      "do": [{ "type": "keep", "actor": "quti" }]
    }
  ],
  "controls": [
    { "type": "predict", "question": "Qutida qanday qiymat qoladi?" }
  ]
}
```

Qoidalar:

- `actors` — kamida bitta; `id`/`type` slug, `label` bo'sh emas, id'lar takrorlanmaydi.
  `flow` turidagi actorlar tartib raqamli tugunlar sifatida strelkalar bilan ulanadi.
  Ixtiyoriy `parent` daraxt (Git) sahnalarida ota actorni ko'rsatadi; noma'lum
  havola va parent tsikli validator xatosi. Ixtiyoriy `edges` (`from`/`to`)
  graf/neyron sahnalarda qirralarni belgilaydi; bo'lmasa qirralar `parent`
  havolalaridan chiqariladi. `graph` actorlar qatlamlar ustunlari bo'yicha joylashadi.
  `plot` actorlari parabolada nuqta chizadi: egri chiziq birinchi slider
  qiymatiga (minimum) siljiydi, nuqta joyi actorning `set` qiymati.
  `memory` actorlari xotira kataklari (nom + qiymat), `code` actorlari
  ko'p qatorli kod: `set` qiymati ajratilgan qator indeksini beradi.
  `table` actorlari labelda pipe-format jadval saqlaydi (`set` = ajratilgan
  qator indeksi). `embedding` actorlarining `set` qiymati `"x,y"` koordinata
  bo'lib, nuqta 2D fazoda chiziladi. `terminal` actorlari labelda virtual
  fayl tizimini deklaratsiya qiladi (`path/` papka, `path = matn` fayl);
  shell buyruqlari (`pwd/ls/cd/cat/echo [> fayl]/clear/help`) va sodda git
  (`init/status/add/commit/log/diff`, `.git/` deklaratsiyasida avtomatik
  init) faqat xotirada ishlaydi.
- `steps` — 1..7 ta; har qadam bitta action (`show`/`hide`/`set`/`keep`) bajaradi va
  caption bilan birga keladi. Action mavjud actorni ko'rsatishi kerak.
- `controls` — kamida bitta `predict` (savoli bilan) majburiy; ixtiyoriy `slider`
  (`label`, `min < max`, ixtiyoriy `step`/`default`/`unit`). `predict` ixtiyoriy
  `options` (kamida 2 ta) va `answer` (options ichidan) olishi mumkin; bo'lmasa
  variantlar sahnadagi `set` qiymatlardan chiqariladi (oxirgisi to'g'ri javob).
- Qo'shimcha maydonlar qabul qilinmaydi. Sxema qoidalarini content-lint,
  id takrorlari va actor havolalarini TS validator (`parseScene`) tekshiradi.

Renderer (M4-02) shu v1 hujjatni o'qiydi; yangi sahna turlari (M4-05+) actor
`type` lug'atini kengaytiradi, sxema major versiyasi sifatida o'sadi.

## Ishlash

- Terminal ko'rinishi (xterm) alohida lazy chunk sifatida yuklanadi — terminali
  bo'lmagan sahnalar xterm'ni tortmaydi.
- Tezlik benchmarki: `SCENE_BENCH=1 pnpm vitest run src/lib/scenes/benchmark.test.ts`
  (parse/step-fold/layout iteratsiyalari; CI'da ham byudjet assert bilan ishlaydi).
